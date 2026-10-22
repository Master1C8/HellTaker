using System;
using System.IO;

public static class MonoFilePathProbe
{
    public static int Main(string[] args)
    {
        if (args.Length != 1) return 64;
        Console.WriteLine("MONO_IOMAP=" + (Environment.GetEnvironmentVariable("MONO_IOMAP") ?? "<unset>"));
        int successes = 0;
        foreach (string suffix in new[] { "\\local\\9.json", "/local/9.json" })
        {
            try
            {
                string[] lines = File.ReadAllLines(args[0] + suffix);
                Console.WriteLine("PATH=" + suffix + " RESULT=read ROWS=" + lines.Length);
                successes++;
            }
            catch (Exception error)
            {
                Console.WriteLine("PATH=" + suffix + " RESULT=" + error.GetType().FullName);
            }
        }
        return successes == 0 ? 1 : 0;
    }
}
