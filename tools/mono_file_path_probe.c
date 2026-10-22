/* Run a read-only managed probe using the game's actual Mono library.
 * This does not run Unity initialization or claim in-game acceptance. */
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>

#define LOAD(name, result, arguments) \
    result (*name) arguments = (result (*) arguments)dlsym(library, #name); \
    if (!name) { fprintf(stderr, "Missing Mono symbol: %s\n", #name); return 65; }

int main(int argc, char **argv) {
    if (argc != 6) {
        fprintf(stderr, "Usage: probe mono-library managed-directory config-file probe-exe game-root\n");
        return 64;
    }
    void *library = dlopen(argv[1], RTLD_NOW | RTLD_GLOBAL);
    if (!library) { fprintf(stderr, "%s\n", dlerror()); return 65; }
    LOAD(mono_set_assemblies_path, void, (const char *));
    LOAD(mono_config_parse, void, (const char *));
    LOAD(mono_jit_init_version, void *, (const char *, const char *));
    LOAD(mono_domain_assembly_open, void *, (void *, const char *));
    LOAD(mono_jit_exec, int, (void *, void *, int, char **));
    LOAD(mono_jit_cleanup, void, (void *));
    mono_set_assemblies_path(argv[2]);
    mono_config_parse(argv[3]);
    void *domain = mono_jit_init_version("file-path-probe", "v4.0.30319");
    if (!domain) return 66;
    void *assembly = mono_domain_assembly_open(domain, argv[4]);
    if (!assembly) return 67;
    char *managed_args[] = {argv[4], argv[5], NULL};
    int result = mono_jit_exec(domain, assembly, 2, managed_args);
    mono_jit_cleanup(domain);
    return result;
}
