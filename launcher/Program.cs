using System;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Text.RegularExpressions;

internal static class Program
{
    private static string Quote(string value)
    {
        return "\"" + Regex.Replace(value, @"(\\*)(""|$)", "$1$1$2")
            .Replace("\"", "\\\"") + "\"";
    }

    private static int Main(string[] args)
    {
        if (args.Length == 0 || args[0] == "--help")
        {
            Console.WriteLine("STAGEnasty new <mesh.nif> <asset-root> <scene.blend> <capture.png>");
            Console.WriteLine("STAGEnasty archive <mesh-path> <scene.blend> <capture.png> --ba2 <file> [--ba2 <file>] [--loose <asset-root>]");
            Console.WriteLine("STAGEnasty render <scene.blend> <capture.png>");
            return 0;
        }

        string root = AppDomain.CurrentDomain.BaseDirectory;
        string script = Path.Combine(root, "tools", "capture_mesh.py");
        string blender = Environment.GetEnvironmentVariable("STAGENASTY_BLENDER") ?? @"D:\Blender\blender.exe";
        if (!File.Exists(blender) || !File.Exists(script))
        {
            Console.Error.WriteLine("Check STAGENASTY_BLENDER and keep tools/capture_mesh.py beside the launcher.");
            return 2;
        }

        var start = new ProcessStartInfo(blender);
        start.UseShellExecute = false;
        start.Arguments = "--background --factory-startup --disable-autoexec --python-exit-code 1 --python "
            + Quote(script) + " -- " + String.Join(" ", args.Select(Quote));
        using (Process process = Process.Start(start))
        {
            process.WaitForExit();
            return process.ExitCode;
        }
    }
}
