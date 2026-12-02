using NetworkDeviceTracker.Commands;
using NetworkDeviceTracker.Persistence;
using NetworkDeviceTracker.Validation;

namespace NetworkDeviceTracker.UI;

/// <summary>
/// Shows the main menu in a loop and runs the option the user chooses until they quit.
/// Errors inside an option are caught here, so one failed operation never closes the program.
/// </summary>
public sealed class MainMenu
{
    /// <summary>The menu number that closes the application.</summary>
    public const int QuitOption = 0;

    private readonly ConsoleUI _ui;
    private readonly MenuCommand[] _commands;

    /// <summary>
    /// Creates the menu. Option 1 runs commands[0], option 2 runs commands[1], and so on.
    /// </summary>
    public MainMenu(ConsoleUI ui, MenuCommand[] commands)
    {
        _ui = ui ?? throw new ArgumentNullException(nameof(ui));
        _commands = commands ?? throw new ArgumentNullException(nameof(commands));
    }

    /// <summary>Runs the menu loop until the user chooses Quit or the input ends.</summary>
    public void Run()
    {
        bool running = true;
        while (running)
        {
            try
            {
                ShowMenu();
                string input = _ui.ReadLine($"Enter your choice ({QuitOption}-{_commands.Length}): ");

                if (!InputValidator.TryParseMenuChoice(input, QuitOption, _commands.Length, out int choice))
                {
                    _ui.WriteError($"'{input}' is not a valid option. " +
                        $"Please enter a number from {QuitOption} to {_commands.Length}.");
                    continue;
                }

                if (choice == QuitOption)
                {
                    running = false;
                }
                else
                {
                    // Polymorphism: the correct subclass's Execute() runs for the chosen option.
                    _commands[choice - 1].Execute();
                }
            }
            catch (InputClosedException)
            {
                _ui.WriteLine();
                _ui.WriteWarning("No more input was received, so the application will close.");
                running = false;
            }
            catch (DataStoreException ex)
            {
                _ui.WriteError(ex.Message);
                _ui.WriteLine("The operation was not completed. Please check the data file and try again.");
            }
            catch (Exception ex)
            {
                // Last line of defence: report the problem and return to the menu instead of crashing.
                _ui.WriteError($"An unexpected error occurred: {ex.Message}");
            }
        }

        _ui.WriteLine("Goodbye!");
    }

    private void ShowMenu()
    {
        _ui.WriteLine();
        _ui.WriteRule('=');
        _ui.WriteLine("   NETWORK DEVICE TRACKER - MAIN MENU");
        _ui.WriteRule('=');
        for (int i = 0; i < _commands.Length; i++)
        {
            _ui.WriteLine($"  {i + 1}. {_commands[i].Title}");
        }

        _ui.WriteLine($"  {QuitOption}. Quit");
        _ui.WriteRule();
    }
}
