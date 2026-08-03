<#
  synthesize.ps1
  ------------------------------------------------------------------
  Speaks input/script.txt with the default built-in Microsoft (SAPI5)
  voice, writes a WAV file, and captures the engine's own SpeakProgress
  events as raw word marks.

  The marks are NOT the pipeline's word timestamps. They are a local
  fallback / sanity source. The authoritative word_timestamps.json comes
  from the external transcription service (see transcription/client.py).

  Each mark carries the character offset back into script.txt, so every
  spoken word can be mapped to the exact substring of the immutable
  script.
#>
param(
    [Parameter(Mandatory = $true)][string]$ScriptPath,
    [Parameter(Mandatory = $true)][string]$OutWav,
    [Parameter(Mandatory = $true)][string]$OutMarks,
    [string]$VoiceName = "",
    [int]$Rate = 0
)

$ErrorActionPreference = "Stop"

$csharp = @'
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Speech.Synthesis;
using System.Text;

public class SapiWordTimer
{
    public static string Speak(string text, string wavPath, string voiceName, int rate)
    {
        var rows = new List<string>();
        var voices = new List<string>();

        using (var synth = new SpeechSynthesizer())
        {
            foreach (var v in synth.GetInstalledVoices())
            {
                if (v.Enabled) voices.Add(v.VoiceInfo.Name);
            }

            if (!string.IsNullOrEmpty(voiceName))
            {
                try { synth.SelectVoice(voiceName); }
                catch { /* fall back to engine default */ }
            }

            synth.Rate = rate;
            synth.SetOutputToWaveFile(wavPath);

            synth.SpeakProgress += delegate(object sender, SpeakProgressEventArgs e)
            {
                if (string.IsNullOrEmpty(e.Text) || e.Text.Trim().Length == 0) return;
                rows.Add(string.Format(
                    CultureInfo.InvariantCulture,
                    "{{\"word\":{0},\"audio_position\":{1:0.000},\"char_position\":{2},\"char_count\":{3}}}",
                    Quote(e.Text), e.AudioPosition.TotalSeconds, e.CharacterPosition, e.CharacterCount));
            };

            synth.Speak(text);
            synth.SetOutputToNull();

            var sb = new StringBuilder();
            sb.Append("{\"voice_used\":").Append(Quote(synth.Voice.Name));
            sb.Append(",\"rate\":").Append(rate);
            sb.Append(",\"installed_voices\":[");
            for (int i = 0; i < voices.Count; i++)
            {
                if (i > 0) sb.Append(",");
                sb.Append(Quote(voices[i]));
            }
            sb.Append("],\"marks\":[").Append(string.Join(",", rows.ToArray())).Append("]}");
            return sb.ToString();
        }
    }

    private static string Quote(string s)
    {
        var sb = new StringBuilder("\"");
        foreach (char c in s)
        {
            switch (c)
            {
                case '"':  sb.Append("\\\""); break;
                case '\\': sb.Append("\\\\"); break;
                case '\n': sb.Append("\\n");  break;
                case '\r': sb.Append("\\r");  break;
                case '\t': sb.Append("\\t");  break;
                default:
                    if (c < 32) sb.Append("\\u").Append(((int)c).ToString("x4"));
                    else sb.Append(c);
                    break;
            }
        }
        return sb.Append("\"").ToString();
    }
}
'@

Add-Type -AssemblyName System.Speech | Out-Null
Add-Type -TypeDefinition $csharp -ReferencedAssemblies System.Speech | Out-Null

$text = [System.IO.File]::ReadAllText((Resolve-Path $ScriptPath))

$wavDir = Split-Path -Parent $OutWav
if (-not (Test-Path $wavDir)) { New-Item -ItemType Directory -Force $wavDir | Out-Null }

$json = [SapiWordTimer]::Speak($text, $OutWav, $VoiceName, $Rate)
[System.IO.File]::WriteAllText($OutMarks, $json, (New-Object System.Text.UTF8Encoding($false)))

Write-Output "wav=$OutWav"
Write-Output "marks=$OutMarks"
