// Compile-time stand-in for BepInEx 5 (only used when BepInEx is not installed).
// Mono binds the unsigned "BepInEx" assembly by name, so the plugin runs against the real one.
using System;
[assembly: System.Reflection.AssemblyVersion("5.4.23.0")]
namespace BepInEx
{
    public abstract class BaseUnityPlugin : UnityEngine.MonoBehaviour { }
    [AttributeUsage(AttributeTargets.Class)]
    public class BepInPlugin : Attribute { public BepInPlugin(string guid, string name, string version) { } }
}
