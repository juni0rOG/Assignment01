// Throwaway tool (not part of the submission): dumps the types and members of the compiled
// NetworkDeviceTracker.dll as JSON so the UML class diagram can be generated from the real code.
using System.Reflection;
using System.Runtime.CompilerServices;
using System.Text.Json;

if (args.Length < 2)
{
    Console.Error.WriteLine("Usage: UmlDump <path to NetworkDeviceTracker.dll> <output.json>");
    return 1;
}

Assembly assembly = Assembly.LoadFrom(Path.GetFullPath(args[0]));
const BindingFlags All = BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance |
                         BindingFlags.Static | BindingFlags.DeclaredOnly;

static string Vis(MethodBase? m) => m is null ? "" :
    m.IsPublic ? "+" : m.IsFamily ? "#" : m.IsPrivate ? "-" : m.IsAssembly ? "~" : "#";
static string FieldVis(FieldInfo f) => f.IsPublic ? "+" : f.IsFamily ? "#" : f.IsPrivate ? "-" : "~";

static string TypeName(Type t)
{
    if (t.IsByRef) return TypeName(t.GetElementType()!);
    Type? nullable = Nullable.GetUnderlyingType(t);
    if (nullable != null) return TypeName(nullable) + "?";
    if (t.IsArray) return TypeName(t.GetElementType()!) + "[]";
    if (t.IsGenericType)
    {
        string name = t.Name[..t.Name.IndexOf('`')];
        if (t.IsGenericType && t.GetGenericTypeDefinition() == typeof(ValueTuple<,>)) name = "ValueTuple";
        return name + "<" + string.Join(", ", t.GetGenericArguments().Select(TypeName)) + ">";
    }
    return t.FullName switch
    {
        "System.String" => "string", "System.Int32" => "int", "System.UInt32" => "uint", "System.Boolean" => "bool",
        "System.Double" => "double", "System.Byte" => "byte", "System.Void" => "void", "System.Char" => "char",
        "System.Object" => "object", "System.Int64" => "long",
        _ => t.Name,
    };
}

static string ParamText(ParameterInfo p)
{
    string prefix = p.IsOut ? "out " : p.ParameterType.IsByRef ? "ref " : "";
    string type = TypeName(p.ParameterType);
    var nullability = new NullabilityInfoContext().Create(p);
    if (nullability.ReadState == NullabilityState.Nullable && !type.EndsWith("?") && !p.ParameterType.IsValueType)
        type += "?";
    if (p.IsOut && nullability.WriteState == NullabilityState.Nullable && !type.EndsWith("?") && !p.ParameterType.GetElementType()!.IsValueType)
        type += "?";
    string def = !p.HasDefaultValue ? "" : " = " + (p.DefaultValue switch
    {
        null => "null",
        Enum e => e.GetType().Name + "." + e,
        string text => "\"" + text + "\"",
        char c => "'" + c + "'",
        bool b => b ? "true" : "false",
        object other => other.ToString(),
    });
    return $"{prefix}{p.Name}: {type}{def}";
}

static string ReturnText(MethodInfo m)
{
    string type = TypeName(m.ReturnType);
    var n = new NullabilityInfoContext().Create(m.ReturnParameter);
    if (n.ReadState == NullabilityState.Nullable && !type.EndsWith("?") && !m.ReturnType.IsValueType) type += "?";
    return type;
}

var types = new List<object>();
foreach (Type t in assembly.GetTypes().Where(t => t.Namespace?.StartsWith("NetworkDeviceTracker") == true
                                                  && !t.IsDefined(typeof(CompilerGeneratedAttribute))
                                                  && !t.Name.StartsWith("<")).OrderBy(t => t.FullName))
{
    string kind = t.IsInterface ? "interface" : t.IsEnum ? "enum" : (t.IsAbstract && t.IsSealed) ? "static class"
        : t.IsAbstract ? "abstract class" : "class";
    var fields = new List<object>();
    var properties = new List<object>();
    var methods = new List<object>();
    var enumValues = new List<string>();

    if (t.IsEnum)
    {
        enumValues.AddRange(Enum.GetNames(t));
    }
    else
    {
        foreach (FieldInfo f in t.GetFields(All).Where(f => !f.IsDefined(typeof(CompilerGeneratedAttribute)) && !f.Name.Contains('<')))
        {
            var n = new NullabilityInfoContext().Create(f);
            string type = TypeName(f.FieldType);
            if (n.ReadState == NullabilityState.Nullable && !type.EndsWith("?") && !f.FieldType.IsValueType) type += "?";
            fields.Add(new { visibility = FieldVis(f), name = f.Name, type, isStatic = f.IsStatic,
                             isConst = f.IsLiteral, isReadOnly = f.IsInitOnly, value = f.IsLiteral ? f.GetRawConstantValue()?.ToString() : null });
        }
        foreach (PropertyInfo p in t.GetProperties(All))
        {
            MethodInfo? getter = p.GetMethod; MethodInfo? setter = p.SetMethod;
            var n = new NullabilityInfoContext().Create(p);
            string type = TypeName(p.PropertyType);
            if (n.ReadState == NullabilityState.Nullable && !type.EndsWith("?") && !p.PropertyType.IsValueType) type += "?";
            bool isAbstract = getter?.IsAbstract == true;
            properties.Add(new { visibility = Vis(getter ?? setter), name = p.Name, type,
                                 getter = Vis(getter), setter = Vis(setter), isStatic = (getter ?? setter)!.IsStatic, isAbstract,
                                 isOverride = getter != null && getter.GetBaseDefinition().DeclaringType != getter.DeclaringType });
        }
        foreach (ConstructorInfo c in t.GetConstructors(All).Where(c => !c.IsStatic))
        {
            if (c.IsPrivate && c.GetParameters().Length == 0 && t.IsAbstract && t.IsSealed) continue;
            methods.Add(new { visibility = Vis(c), name = t.Name, parameters = c.GetParameters().Select(ParamText).ToArray(),
                              returnType = "", isStatic = false, isAbstract = false, isVirtual = false, isOverride = false, isConstructor = true });
        }
        foreach (MethodInfo m in t.GetMethods(All).Where(m => !m.IsSpecialName && !m.IsDefined(typeof(CompilerGeneratedAttribute)) && !m.Name.Contains('<')))
        {
            bool isOverride = m.GetBaseDefinition().DeclaringType != m.DeclaringType;
            methods.Add(new { visibility = Vis(m), name = m.Name, parameters = m.GetParameters().Select(ParamText).ToArray(),
                              returnType = ReturnText(m), isStatic = m.IsStatic, isAbstract = m.IsAbstract,
                              isVirtual = m.IsVirtual && !m.IsFinal && !m.IsAbstract && !isOverride, isOverride, isConstructor = false });
        }
    }

    types.Add(new
    {
        name = t.Name, fullName = t.FullName, @namespace = t.Namespace, kind,
        isSealed = t.IsSealed && !t.IsAbstract,
        baseType = t.BaseType is { } b && b != typeof(object) && b != typeof(Enum) && b != typeof(ValueType) ? TypeName(b) : null,
        interfaces = t.GetInterfaces().Where(i => i.Namespace?.StartsWith("NetworkDeviceTracker") == true).Select(TypeName).ToArray(),
        enumValues, fields, properties, methods,
    });
}

File.WriteAllText(args[1], JsonSerializer.Serialize(types, new JsonSerializerOptions { WriteIndented = true }));
Console.WriteLine($"Wrote {types.Count} types to {args[1]}");
return 0;
