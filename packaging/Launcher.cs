// The Windows entry point: unpacks the support files, installs the pinned build tools on first use and starts tools/desktop.py.
// Adapted from my Tourist Trophy port.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.IO.Compression;
using System.IO.Pipes;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;
using System.Threading;
using System.Threading.Tasks;
using System.Windows.Forms;

[assembly: AssemblyTitle("Battle Gear 3 Recomp")]
[assembly: AssemblyProduct("Battle Gear 3 Recomp")]
[assembly: AssemblyDescription("Builds and starts Battle Gear 3 from your own PlayStation 2 disc")]
[assembly: AssemblyCompany("PipeKnight")]
[assembly: AssemblyCopyright("Copyright (c) 2026 PipeKnight, MIT licence")]
[assembly: AssemblyVersion("@NUMBER@.0")]
[assembly: AssemblyFileVersion("@NUMBER@.0")]
[assembly: AssemblyInformationalVersion("@VERSION@")]

class Launcher {
    const string Title = "Battle Gear 3 Recomp";

    [DllImport("kernel32.dll")]
    static extern uint GetConsoleProcessList(uint[] list, uint size);

    [DllImport("kernel32.dll")]
    static extern bool FreeConsole();

    [DllImport("kernel32.dll")]
    static extern bool SetStdHandle(int which, IntPtr handle);

    [DllImport("kernel32.dll", CharSet = CharSet.Unicode)]
    static extern IntPtr CreateJobObject(IntPtr security, string name);

    [DllImport("kernel32.dll")]
    static extern bool SetInformationJobObject(IntPtr job, int kind, byte[] limits, uint size);

    [DllImport("kernel32.dll")]
    static extern bool AssignProcessToJobObject(IntPtr job, IntPtr process);

    // Whoever ends this program ends only this one process. Windows then ends the installer, the setup or the game with it, because nobody else holds
    // the job. Without that they would go on unseen, and the next start would wait for them. From my port of the first WRC (1c14f6d).
    static IntPtr together;
    static bool EndTogether(bool wanted) {
        var limits = new byte[144];  // JOBOBJECT_EXTENDED_LIMIT_INFORMATION of a 64-bit program
        if (wanted) limits[17] = 0x20;  // LimitFlags at 16: JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE, 0x2000
        return SetInformationJobObject(together, 9, limits, (uint)limits.Length);
    }

    static void TieTogether() {
        together = CreateJobObject(IntPtr.Zero, null);
        if (together == IntPtr.Zero || !EndTogether(true) || !AssignProcessToJobObject(together, Process.GetCurrentProcess().Handle))
            Console.Error.WriteLine("The parts of the setup are not tied together");
    }

    static AnonymousPipeServerStream input;  // stays open as long as this program runs

    // Once FreeConsole has closed the console, the number of its input means nothing, and whoever started this program can leave such a number too.
    // Python then fails with "[WinError 50] The request is not supported". No program behind this one reads its input, so all get an empty one.
    static void EmptyInput() {
        input = new AnonymousPipeServerStream(PipeDirection.Out, HandleInheritability.Inheritable);
        if (SetStdHandle(-10, input.ClientSafePipeHandle.DangerousGetHandle())) input.SafePipeHandle.Close();
    }

    [DllImport("kernel32.dll", CharSet = CharSet.Unicode)]
    static extern uint GetShortPathName(string path, StringBuilder result, uint size);

    // A quick look before anything is downloaded; tools/disc.py does the full check. Returns null for the right disc.
    static string WrongDisc(string path) {
        int[,] layouts = {{2048, 0}};
        using (var file = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.ReadWrite)) {
            var sector = new byte[2048];
            for (int i = 0; i < layouts.GetLength(0); ++i) {
                Func<int, string> read = lba => {
                    file.Position = (long)lba * layouts[i, 0] + layouts[i, 1];
                    int got = 0, n;
                    while (got < sector.Length && (n = file.Read(sector, got, sector.Length - got)) > 0) got += n;
                    return got == sector.Length ? Encoding.ASCII.GetString(sector) : "";
                };
                string volume = read(16);
                if (volume.Length < 6 || volume.Substring(1, 5) != "CD001") continue;
                // The root directory says where SYSTEM.CNF is; on this disc it lies behind two big data files. The size need not be whole sectors.
                read(16);
                int root = BitConverter.ToInt32(sector, 158), size = BitConverter.ToInt32(sector, 166), config = -1;
                for (int part = 0; part < Math.Min((size + 2047) / 2048, 64) && config < 0; ++part) {
                    read(root + part);
                    for (int at = 0; at + 33 < sector.Length && sector[at] > 33 && at + sector[at] <= sector.Length; at += sector[at])
                        if (sector[at + 32] >= 10 && at + 43 <= sector.Length &&
                            Encoding.ASCII.GetString(sector, at + 33, 10).ToUpperInvariant() == "SYSTEM.CNF") config = BitConverter.ToInt32(sector, at + 2);
                }
                if (config <= 0) return "This image has no SYSTEM.CNF, so it is not a complete PlayStation 2 game disc.";
                string start = read(config);
                if (Regex.IsMatch(start, @"BOOT2\s*=\s*cdrom0:\\?SLPM_654\.34", RegexOptions.IgnoreCase)) return null;
                // Name what is there: a report with this line tells which disc it was.
                Match boot = Regex.Match(start, @"BOOT2\s*=\s*([\x21-\x7e]{1,60})"), version = Regex.Match(start, @"VER\s*=\s*([\x21-\x7e]{1,20})");
                return "This disc starts " + (boot.Success ? boot.Groups[1].Value : "no PlayStation 2 program") + ", version " +
                    (version.Success ? version.Groups[1].Value : "not named") + ". Expected Battle Gear 3, Japan, SLPM-65434: cdrom0:\\SLPM_654.34;1, version 1.02.";
            }
        }
        return "This file is not a PlayStation 2 disc image (.iso).";
    }

    // CMake reads its own folder as a pattern, so square brackets in the path break it.
    static string CMakeBin(string portable, string tmp) {
        string root = Path.Combine(portable, "cmake");
        if (root.Contains("[")) {
            var alias = new StringBuilder(32768);
            uint length = GetShortPathName(root, alias, (uint)alias.Capacity);
            if (length > 0 && length < alias.Capacity && !alias.ToString().Contains("[")) {
                root = alias.ToString();
            } else {
                string copy = Path.Combine(tmp, "cmake");
                if (copy.Contains("[")) throw new IOException("CMake needs a TEMP folder without square brackets.");
                foreach (string file in Directory.EnumerateFiles(root, "*", SearchOption.AllDirectories)) {
                    string target = Path.Combine(copy, file.Substring(root.Length + 1));
                    Directory.CreateDirectory(Path.GetDirectoryName(target));
                    File.Copy(file, target);
                }
                root = copy;
            }
        }
        return Path.Combine(root, "bin");
    }

    static string Quote(string value) {
        return "\"" + Regex.Replace(value, "(\\\\*)(\"|$)", m =>
            m.Groups[1].Value + m.Groups[1].Value + (m.Groups[2].Length == 0 ? "" : "\\\"")) + "\"";
    }

    static int Run(string file, List<string> args, bool quiet = false) {
        var start = new ProcessStartInfo(file, String.Join(" ", args.ConvertAll(Quote)));
        start.UseShellExecute = false;
        start.CreateNoWindow = start.RedirectStandardOutput = start.RedirectStandardError = quiet;
        using (var child = Process.Start(start)) {
            if (quiet) {  // without a console the messages have to be passed on to whoever started this program
                var said = new[] {child.StandardOutput.BaseStream.CopyToAsync(Console.OpenStandardOutput()),
                    child.StandardError.BaseStream.CopyToAsync(Console.OpenStandardError())};
                try { Task.WaitAll(said); } catch (AggregateException) {}
            }
            child.WaitForExit();
            return child.ExitCode;
        }
    }

    static int InstallTools(string powershell, string tmp, string portable) {
        string key;
        using (var hash = SHA256.Create())
            key = BitConverter.ToString(hash.ComputeHash(Encoding.UTF8.GetBytes(Path.GetFullPath(portable).ToUpperInvariant())));
        // Two first starts at once must not unpack into the same folder.
        using (var gate = new Mutex(false, @"Local\BattleGear3.Tools." + key)) {
            try {
                if (!gate.WaitOne(TimeSpan.FromMinutes(30))) throw new TimeoutException("Another tool installation is still running.");
            } catch (AbandonedMutexException) {}
            try {
                return Run(powershell, new List<string> {"-NoProfile", "-NonInteractive", "-ExecutionPolicy", "RemoteSigned",
                    "-File", Path.Combine(tmp, "portable.ps1"), "-Dir", portable});
            } finally {
                gate.ReleaseMutex();
            }
        }
    }

    static string Option(List<string> args, string name) {
        int i = args.IndexOf(name);
        return i >= 0 && i + 1 < args.Count ? args[i + 1] : null;
    }

    [STAThread]
    static int Main(string[] command) {
        var args = new List<string>(command);
        if (args.Contains("--version")) {
            Console.WriteLine(Title + " " + Assembly.GetExecutingAssembly()
                .GetCustomAttribute<AssemblyInformationalVersionAttribute>().InformationalVersion);
            return 0;
        }
        if (args.Contains("--help") || args.Contains("-h")) {
            Console.WriteLine(Title + " --disc IMAGE [--inspect-disc | --prepare | --direct]");
            Console.WriteLine("  IMAGE is your own Battle Gear 3 disc (Japan, SLPM-65434): an .iso image");
            Console.WriteLine("  [--data-dir DIR] [--setup-dir DIR] [--jobs N] [--cpu auto|avx2|sse4.1|sse2] [--frames N] [--no-card]");
            Console.WriteLine("  [--controls classic|racing-triggers|wheel]");
            Console.WriteLine("  [--fullscreen] [--size WIDTHxHEIGHT] [--scale auto|1|2|3|4|low-spec] [--vsync on|off]");
            Console.WriteLine("  [--api auto|dx12|vulkan|software] [--presentation standard|sdl]");
            return 0;
        }
        bool interactive = args.Count == 0;
        // A launcher starts the finished game: no empty console window of our own beside it. One that somebody else uses, such as a terminal, stays.
        bool quiet = args.Contains("--direct") && GetConsoleProcessList(new uint[2], 2) < 2;
        if (quiet) FreeConsole();
        EmptyInput();
        string tmp = Path.Combine(Path.GetTempPath(), "bg3-" + Guid.NewGuid().ToString("N"));
        try {
            string data = Option(args, "--data-dir");
            data = data != null ? Path.GetFullPath(data) : Path.Combine(
                Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "BattleGear3Recomp");
            string remembered = Path.Combine(data, "disc.txt");
            if (interactive) {  // the disc image of the last time, or ask
                string image = File.Exists(remembered) ? File.ReadAllText(remembered).Trim() : "";
                if (!File.Exists(image)) {
                    using (var dialog = new OpenFileDialog()) {
                        dialog.Title = "Select your Battle Gear 3 disc image (Japan, SLPM-65434)";
                        dialog.Filter = "PS2 disc image|*.iso";
                        if (dialog.ShowDialog() != DialogResult.OK) return 0;
                        image = dialog.FileName;
                    }
                }
                args.AddRange(new[] {"--disc", image});
            }
            string disc = Option(args, "--disc");
            if (disc == null) throw new ArgumentException("Expected --disc IMAGE");
            string wrong = WrongDisc(disc);
            if (wrong != null) {
                if (args.Contains("--prepare")) Console.WriteLine("wrong-input game " + wrong);  // RecompLauncher asks again
                throw new InvalidDataException(wrong);
            }
            if (args.Contains("--inspect-disc")) {
                Console.WriteLine("SLPM-65434");
                return 0;
            }
            if (interactive) {
                Directory.CreateDirectory(data);
                File.WriteAllText(remembered, disc);
            }
            TieTogether();
            Directory.CreateDirectory(tmp);
            using (var resource = Assembly.GetExecutingAssembly().GetManifestResourceStream("Support"))
            using (var archive = new ZipArchive(resource)) archive.ExtractToDirectory(tmp);
            Environment.SetEnvironmentVariable("BATTLE_GEAR_3_DATA", data);
            string portable = Path.Combine(data, "cache", "portable");
            if (!args.Contains("--direct")) {
                string powershell = Path.Combine(Environment.SystemDirectory, @"WindowsPowerShell\v1.0\powershell.exe");
                // Modules of PowerShell 7 do not load in Windows PowerShell.
                Environment.SetEnvironmentVariable("PSModulePath", Path.Combine(Path.GetDirectoryName(powershell), "Modules"));
                int status = InstallTools(powershell, tmp, portable);
                if (status != 0) throw new InvalidOperationException("The build tools could not be installed; see the messages above.");
            }
            string python = Path.Combine(portable, @"python\python.exe");
            if (!File.Exists(python)) throw new InvalidOperationException("The game is not prepared yet; run --prepare");
            var path = new List<string>();
            if (!args.Contains("--direct")) path.Add(CMakeBin(portable, tmp));
            foreach (string sub in new[] {@"llvm-mingw\bin", "ninja", "python"}) path.Add(Path.Combine(portable, sub));
            path.Add(Environment.SystemDirectory);
            Environment.SetEnvironmentVariable("PATH", String.Join(";", path));
            Environment.SetEnvironmentVariable("CXX", "clang++");
            // UTF-8 for all that Python reads and prints. In the old code page of Windows some letters of a folder's name stop the setup.
            args.InsertRange(0, new[] {"-I", "-X", "utf8", "-B", Path.Combine(tmp, @"tools\desktop.py")});
            int code = Run(python, args, quiet);
            // An editor that the player opened from the game with keys.ini belongs to the job too. It stays open. From R: Racing Evolution (be22391).
            EndTogether(false);
            if (code == 3 && interactive) MessageBox.Show("The game is already running. Close it before you start it again.", Title);
            else if (code != 0 && interactive) MessageBox.Show("Battle Gear 3 stopped with an error. The console window and the logs folder in\n" +
                data + "\nsay why.", Title);
            return code;
        } catch (Exception e) {
            Console.Error.WriteLine("Error: " + e.Message);
            if (interactive) MessageBox.Show(e.Message, Title);
            return 1;
        } finally {
            try { if (Directory.Exists(tmp)) Directory.Delete(tmp, true); } catch (IOException) {} catch (UnauthorizedAccessException) {}
        }
    }
}
