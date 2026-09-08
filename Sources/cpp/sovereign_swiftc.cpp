// ============================================================================
// ⚡ SOVEREIGN SWIFT COMPILER INTERCEPTOR & CAS OBJECT CACHE (SWIFT_EXEC)
// High-Velocity Apple Silicon Compiler Proxy for Xcode
// (C) 2026 Sovereign Byte Technology. All Rights Reserved.
// Guarded by: Project HANU Air-Gap Sentinel (Zero Cloud Telemetry)
// ============================================================================

#include <iostream>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>
#include <unordered_map>
#include <chrono>
#include <cstdlib>
#include <cstdio>
#include <cstring>
#include <sys/stat.h>
#include <sys/types.h>
#include <unistd.h>
#include <dirent.h>
#include <fcntl.h>
#include <array>
#include <memory>
#include <iomanip>

namespace SovereignSwiftc {

    // Simple, robust SHA-256 implementation (Zero external dependency)
    namespace Hash {
        struct SHA256_CTX {
            uint8_t data[64];
            uint32_t datalen;
            uint64_t bitlen;
            uint32_t state[8];
        };

        #define ROTRIGHT(a,b) (((a) >> (b)) | ((a) << (32-(b))))
        #define CH(x,y,z) (((x) & (y)) ^ (~(x) & (z)))
        #define MAJ(x,y,z) (((x) & (y)) ^ ((x) & (z)) ^ ((y) & (z)))
        #define EP0(x) (ROTRIGHT(x,2) ^ ROTRIGHT(x,13) ^ ROTRIGHT(x,22))
        #define EP1(x) (ROTRIGHT(x,6) ^ ROTRIGHT(x,11) ^ ROTRIGHT(x,25))
        #define SIG0(x) (ROTRIGHT(x,7) ^ ROTRIGHT(x,18) ^ ((x) >> 3))
        #define SIG1(x) (ROTRIGHT(x,17) ^ ROTRIGHT(x,19) ^ ((x) >> 10))

        static const uint32_t k[64] = {
            0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
            0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
            0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
            0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
            0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,
            0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
            0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,
            0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2
        };

        void sha256_transform(SHA256_CTX *ctx, const uint8_t data[]) {
            uint32_t a, b, c, d, e, f, g, h, i, j, t1, t2, m[64];
            for (i = 0, j = 0; i < 16; ++i, j += 4)
                m[i] = (data[j] << 24) | (data[j + 1] << 16) | (data[j + 2] << 8) | (data[j + 3]);
            for ( ; i < 64; ++i)
                m[i] = SIG1(m[i - 2]) + m[i - 7] + SIG0(m[i - 15]) + m[i - 16];
            a = ctx->state[0]; b = ctx->state[1]; c = ctx->state[2]; d = ctx->state[3];
            e = ctx->state[4]; f = ctx->state[5]; g = ctx->state[6]; h = ctx->state[7];
            for (i = 0; i < 64; ++i) {
                t1 = h + EP1(e) + CH(e,f,g) + k[i] + m[i];
                t2 = EP0(a) + MAJ(a,b,c);
                h = g; g = f; f = e; e = d + t1;
                d = c; c = b; b = a; a = t1 + t2;
            }
            ctx->state[0] += a; ctx->state[1] += b; ctx->state[2] += c; ctx->state[3] += d;
            ctx->state[4] += e; ctx->state[5] += f; ctx->state[6] += g; ctx->state[7] += h;
        }

        void sha256_init(SHA256_CTX *ctx) {
            ctx->datalen = 0; ctx->bitlen = 0;
            ctx->state[0] = 0x6a09e667; ctx->state[1] = 0xbb67ae85; ctx->state[2] = 0x3c6ef372; ctx->state[3] = 0xa54ff53a;
            ctx->state[4] = 0x510e527f; ctx->state[5] = 0x9b05688c; ctx->state[6] = 0x1f83d9ab; ctx->state[7] = 0x5be0cd19;
        }

        void sha256_update(SHA256_CTX *ctx, const uint8_t data[], size_t len) {
            for (size_t i = 0; i < len; ++i) {
                ctx->data[ctx->datalen] = data[i];
                ctx->datalen++;
                if (ctx->datalen == 64) {
                    sha256_transform(ctx, ctx->data);
                    ctx->bitlen += 512;
                    ctx->datalen = 0;
                }
            }
        }

        void sha256_final(SHA256_CTX *ctx, uint8_t hash[]) {
            uint32_t i = ctx->datalen;
            if (ctx->datalen < 56) {
                ctx->data[i++] = 0x80;
                while (i < 56) ctx->data[i++] = 0x00;
            } else {
                ctx->data[i++] = 0x80;
                while (i < 64) ctx->data[i++] = 0x00;
                sha256_transform(ctx, ctx->data);
                memset(ctx->data, 0, 56);
            }
            ctx->bitlen += ctx->datalen * 8;
            ctx->data[63] = ctx->bitlen;
            ctx->data[62] = ctx->bitlen >> 8;
            ctx->data[61] = ctx->bitlen >> 16;
            ctx->data[60] = ctx->bitlen >> 24;
            ctx->data[59] = ctx->bitlen >> 32;
            ctx->data[58] = ctx->bitlen >> 40;
            ctx->data[57] = ctx->bitlen >> 48;
            ctx->data[56] = ctx->bitlen >> 56;
            sha256_transform(ctx, ctx->data);
            for (i = 0; i < 4; ++i) {
                hash[i]      = (ctx->state[0] >> (24 - i * 8)) & 0x000000ff;
                hash[i + 4]  = (ctx->state[1] >> (24 - i * 8)) & 0x000000ff;
                hash[i + 8]  = (ctx->state[2] >> (24 - i * 8)) & 0x000000ff;
                hash[i + 12] = (ctx->state[3] >> (24 - i * 8)) & 0x000000ff;
                hash[i + 16] = (ctx->state[4] >> (24 - i * 8)) & 0x000000ff;
                hash[i + 20] = (ctx->state[5] >> (24 - i * 8)) & 0x000000ff;
                hash[i + 24] = (ctx->state[6] >> (24 - i * 8)) & 0x000000ff;
                hash[i + 28] = (ctx->state[7] >> (24 - i * 8)) & 0x000000ff;
            }
        }

        std::string bytes_to_hex(const uint8_t bytes[32]) {
            std::ostringstream oss;
            for (int i = 0; i < 32; ++i) {
                oss << std::hex << std::setw(2) << std::setfill('0') << static_cast<int>(bytes[i]);
            }
            return oss.str();
        }

        std::string hash_string(const std::string& input) {
            SHA256_CTX ctx;
            sha256_init(&ctx);
            sha256_update(&ctx, reinterpret_cast<const uint8_t*>(input.data()), input.size());
            uint8_t hash[32];
            sha256_final(&ctx, hash);
            return bytes_to_hex(hash);
        }

        std::string hash_file(const std::string& path) {
            FILE* f = fopen(path.c_str(), "rb");
            if (!f) return "";
            SHA256_CTX ctx;
            sha256_init(&ctx);
            uint8_t buf[8192];
            size_t n = 0;
            while ((n = fread(buf, 1, sizeof(buf), f)) > 0) {
                sha256_update(&ctx, buf, n);
            }
            fclose(f);
            uint8_t hash[32];
            sha256_final(&ctx, hash);
            return bytes_to_hex(hash);
        }
    } // namespace Hash

    // System Utilities
    std::string get_home_dir() {
        const char* h = getenv("HOME");
        return h ? std::string(h) : "/tmp";
    }

    std::string get_cache_root() {
        const char* custom = getenv("SOVEREIGN_CACHE_DIR");
        if (custom && strlen(custom) > 0) return std::string(custom);
        return get_home_dir() + "/.sovereign/cache";
    }

    bool ensure_directory(const std::string& path) {
        std::string current;
        for (size_t i = 0; i < path.size(); ++i) {
            current += path[i];
            if (path[i] == '/' || i == path.size() - 1) {
                mkdir(current.c_str(), 0755);
            }
        }
        return true;
    }

    bool copy_file_fast(const std::string& src, const std::string& dst) {
        int in_fd = open(src.c_str(), O_RDONLY);
        if (in_fd < 0) return false;

        // Try link first (instant zero-copy hardlink on same filesystem)
        unlink(dst.c_str());
        if (link(src.c_str(), dst.c_str()) == 0) {
            close(in_fd);
            return true;
        }

        // Fallback: regular buffer copy
        int out_fd = open(dst.c_str(), O_WRONLY | O_CREAT | O_TRUNC, 0644);
        if (out_fd < 0) {
            close(in_fd);
            return false;
        }

        char buffer[16384];
        ssize_t bytes;
        while ((bytes = read(in_fd, buffer, sizeof(buffer))) > 0) {
            write(out_fd, buffer, bytes);
        }
        close(in_fd);
        close(out_fd);
        return true;
    }

    std::string find_host_swiftc() {
        const char* custom = getenv("SOVEREIGN_REAL_SWIFTC");
        if (custom && access(custom, X_OK) == 0) return custom;

        // Standard Apple Toolchain paths
        std::vector<std::string> candidates = {
            "/Applications/Xcode.app/Contents/Developer/Toolchains/XcodeDefault.xctoolchain/usr/bin/swiftc",
            "/Library/Developer/CommandLineTools/usr/bin/swiftc",
            "/usr/bin/swiftc"
        };
        for (const auto& p : candidates) {
            if (access(p.c_str(), X_OK) == 0) return p;
        }
        return "/usr/bin/swiftc";
    }

    struct CompileInvocation {
        bool is_compile = false;
        std::string output_file;
        std::string emit_module_path;
        std::string emit_module_doc_path;
        std::string emit_dependencies_path;
        std::vector<std::string> source_files;
        std::vector<std::string> flags;
    };

    CompileInvocation parse_args(int argc, char* argv[]) {
        CompileInvocation inv;
        for (int i = 1; i < argc; ++i) {
            std::string arg = argv[i];
            if (arg == "-c" || arg == "-emit-object") {
                inv.is_compile = true;
            } else if (arg == "-o" && i + 1 < argc) {
                inv.output_file = argv[++i];
            } else if (arg == "-emit-module-path" && i + 1 < argc) {
                inv.emit_module_path = argv[++i];
            } else if (arg == "-emit-module-doc-path" && i + 1 < argc) {
                inv.emit_module_doc_path = argv[++i];
            } else if (arg == "-emit-dependencies-path" && i + 1 < argc) {
                inv.emit_dependencies_path = argv[++i];
            } else if (arg.size() > 6 && arg.substr(arg.size() - 6) == ".swift") {
                inv.source_files.push_back(arg);
            } else {
                inv.flags.push_back(arg);
            }
        }
        return inv;
    }

    void record_cache_stat(bool hit, double elapsed_ms) {
        std::string stats_file = get_cache_root() + "/stats.txt";
        ensure_directory(get_cache_root());
        std::ofstream ofs(stats_file, std::ios::app);
        if (ofs.is_open()) {
            ofs << (hit ? "HIT" : "MISS") << " " << std::fixed << std::setprecision(2) << elapsed_ms << "ms\n";
        }
    }

    void print_stats() {
        std::string stats_file = get_cache_root() + "/stats.txt";
        std::ifstream ifs(stats_file);
        if (!ifs.is_open()) {
            std::cout << "📊 Sovereign Swiftc Cache: No records yet.\n";
            return;
        }
        int hits = 0, misses = 0;
        double hit_time = 0, miss_time = 0;
        std::string type, time_str;
        while (ifs >> type >> time_str) {
            double t = std::atof(time_str.c_str());
            if (type == "HIT") { hits++; hit_time += t; }
            else { misses++; miss_time += t; }
        }
        int total = hits + misses;
        double ratio = total > 0 ? (hits * 100.0 / total) : 0.0;
        double avg_hit = hits > 0 ? (hit_time / hits) : 0.0;
        double avg_miss = misses > 0 ? (miss_time / misses) : 0.0;
        std::cout << "======================================================================\n";
        std::cout << "⚡ SOVEREIGN SWIFTC CAS COMPILATION CACHE STATS\n";
        std::cout << "======================================================================\n";
        std::cout << "  • Total Invocations : " << total << "\n";
        std::cout << "  • Cache Hits        : " << hits << " (" << std::fixed << std::setprecision(1) << ratio << "%)\n";
        std::cout << "  • Cache Misses      : " << misses << "\n";
        std::cout << "  • Avg Hit Latency   : " << std::fixed << std::setprecision(2) << avg_hit << " ms\n";
        std::cout << "  • Avg Miss Latency  : " << std::fixed << std::setprecision(2) << avg_miss << " ms\n";
        std::cout << "  • Est. CPU Time Saved: " << (hits * 0.75) << " seconds\n";
        std::cout << "  • Cache Directory   : " << get_cache_root() << "/objects\n";
        std::cout << "======================================================================\n";
    }

    void clean_cache() {
        std::string cmd = "rm -rf \"" + get_cache_root() + "\"";
        system(cmd.c_str());
        std::cout << "✅ Cleared Sovereign Swiftc CAS object cache.\n";
    }

} // namespace SovereignSwiftc

int main(int argc, char* argv[]) {
    // 1. Check for standalone CLI flags
    if (argc > 1) {
        std::string first = argv[1];
        if (first == "--cache-stats") {
            SovereignSwiftc::print_stats();
            return 0;
        } else if (first == "--cache-clean") {
            SovereignSwiftc::clean_cache();
            return 0;
        } else if (first == "--sovereign-version") {
            std::cout << "Sovereign Swiftc Proxy v2.0 (Project HANU Guarded, Apple Silicon Optimized)\n";
            return 0;
        }
    }

    auto start_time = std::chrono::high_resolution_clock::now();
    std::string real_swiftc = SovereignSwiftc::find_host_swiftc();

    SovereignSwiftc::CompileInvocation inv = SovereignSwiftc::parse_args(argc, argv);

    // Only apply CAS caching on compilation commands that produce an object file
    if (inv.is_compile && !inv.output_file.empty() && !inv.source_files.empty()) {
        std::string signature_inputs;

        // Hash input sources
        for (const auto& src : inv.source_files) {
            signature_inputs += src + ":" + SovereignSwiftc::Hash::hash_file(src) + ";";
        }

        // Hash compile flags
        for (const auto& flg : inv.flags) {
            signature_inputs += flg + " ";
        }

        std::string cas_key = SovereignSwiftc::Hash::hash_string(signature_inputs);
        std::string cas_dir = SovereignSwiftc::get_cache_root() + "/objects/" + cas_key.substr(0, 2) + "/" + cas_key;
        std::string cached_obj = cas_dir + "/out.o";
        std::string cached_mod = cas_dir + "/out.swiftmodule";
        std::string cached_doc = cas_dir + "/out.swiftdoc";

        // CHECK CAS CACHE HIT
        struct stat st;
        if (stat(cached_obj.c_str(), &st) == 0 && st.st_size > 0) {
            // Instant Cache Hit!
            SovereignSwiftc::copy_file_fast(cached_obj, inv.output_file);
            if (!inv.emit_module_path.empty() && stat(cached_mod.c_str(), &st) == 0) {
                SovereignSwiftc::copy_file_fast(cached_mod, inv.emit_module_path);
            }
            if (!inv.emit_module_doc_path.empty() && stat(cached_doc.c_str(), &st) == 0) {
                SovereignSwiftc::copy_file_fast(cached_doc, inv.emit_module_doc_path);
            }

            auto end_time = std::chrono::high_resolution_clock::now();
            double elapsed = std::chrono::duration<double, std::milli>(end_time - start_time).count();
            SovereignSwiftc::record_cache_stat(true, elapsed);
            return 0; // Success in < 2ms!
        }

        // CACHE MISS: Execute real swiftc
        std::string exec_cmd = "\"" + real_swiftc + "\"";
        for (int i = 1; i < argc; ++i) {
            exec_cmd += " \"" + std::string(argv[i]) + "\"";
        }

        int exit_code = system(exec_cmd.c_str());
        auto end_time = std::chrono::high_resolution_clock::now();
        double elapsed = std::chrono::duration<double, std::milli>(end_time - start_time).count();

        if (exit_code == 0) {
            // Save compilation output to CAS
            SovereignSwiftc::ensure_directory(cas_dir);
            if (stat(inv.output_file.c_str(), &st) == 0 && st.st_size > 0) {
                SovereignSwiftc::copy_file_fast(inv.output_file, cached_obj);
            }
            if (!inv.emit_module_path.empty() && stat(inv.emit_module_path.c_str(), &st) == 0) {
                SovereignSwiftc::copy_file_fast(inv.emit_module_path, cached_mod);
            }
            if (!inv.emit_module_doc_path.empty() && stat(inv.emit_module_doc_path.c_str(), &st) == 0) {
                SovereignSwiftc::copy_file_fast(inv.emit_module_doc_path, cached_doc);
            }
            SovereignSwiftc::record_cache_stat(false, elapsed);
        }
        return WEXITSTATUS(exit_code);
    }

    // Passthrough for non-compilation invocations (e.g. swiftc -v, swiftc -emit-sil, driver planning)
    std::string passthrough_cmd = "\"" + real_swiftc + "\"";
    for (int i = 1; i < argc; ++i) {
        passthrough_cmd += " \"" + std::string(argv[i]) + "\"";
    }
    int code = system(passthrough_cmd.c_str());
    return WEXITSTATUS(code);
}
