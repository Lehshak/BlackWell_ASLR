// Part B baseline: a plain CUDA program (no vLLM) that prints where things land.
// Object names match Table 3 of "Demystifying and Exploiting ASLR on NVIDIA GPUs"
// (S&P 2026) so results can be compared row by row. Run many times (fresh process
// each time). Output: one JSON object on stdout.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <dlfcn.h>
#include <sys/ipc.h>
#include <sys/shm.h>
#include <cuda_runtime.h>

#define CK(x) do { cudaError_t e = (x); if (e != cudaSuccess) { \
  fprintf(stderr, "%s failed: %s\n", #x, cudaGetErrorString(e)); return 1; } } while (0)
typedef unsigned long long u64;

__constant__ int user_const[4];          // GPU "user-declared constant"
int cpu_global = 1;                       // CPU "global variables"
__device__ __noinline__ int dev_func(int x) { return x + 1; }

__global__ void probe_kernel(u64* out) {
  __shared__ int sh[32];
  volatile int local[4];
  local[0] = threadIdx.x; sh[threadIdx.x % 32] = local[0];
  if (threadIdx.x == 0) {
    int (*fp)(int) = dev_func;
    void* h = malloc(16);                 // device-side heap
    out[0] = (u64)fp;                     // code offset only, not printed
    out[1] = (u64)(uintptr_t)&local[0];   // GPU local stack
    out[2] = (u64)(uintptr_t)h;           // GPU heap
    free(h);
  }
}

int main() {
  int stack_var = 0;
  void* heap16 = malloc(16);
  int shmid = shmget(IPC_PRIVATE, 4096, IPC_CREAT | 0600);
  void* shm = shmat(shmid, NULL, 0);
  shmctl(shmid, IPC_RMID, NULL);
  void* glibc_system = dlsym(RTLD_DEFAULT, "system");
  void* libcuda = dlopen("libcuda.so.1", RTLD_NOW);
  void* cuda_lib = libcuda ? dlsym(libcuda, "cuInit") : NULL;

  CK(cudaFree(0));
  void *d_256B, *d_2MB, *d_1GB, *uconst;
  CK(cudaMalloc(&d_256B, 256));
  CK(cudaMalloc(&d_2MB, 2ull << 20));
  CK(cudaMalloc(&d_1GB, 1ull << 30));
  CK(cudaGetSymbolAddress(&uconst, user_const));
  u64 *d_out, g[3] = {0, 0, 0};
  CK(cudaMalloc(&d_out, sizeof(g)));
  probe_kernel<<<1, 32>>>(d_out);
  CK(cudaDeviceSynchronize());
  CK(cudaMemcpy(g, d_out, sizeof(g), cudaMemcpyDeviceToHost));

  cudaDeviceProp p; CK(cudaGetDeviceProperties(&p, 0));
  printf("{\"gpu\": \"%s\", \"cc\": \"%d.%d\", \"addrs\": {\n", p.name, p.major, p.minor);
  // First entry = anchor for Hcorr in entropy.py. GPU .text is not printed: a device
  // function pointer is an offset inside the code segment (e.g. 496), not its address.
  printf("\"GPU user-declared constant\": %llu,\n", (u64)(uintptr_t)uconst);
  printf("\"GPU local stack\": %llu,\n", g[1]);
  printf("\"GPU heap\": %llu,\n", g[2]);
  printf("\"GPU cudaMalloc 256B\": %llu,\n", (u64)(uintptr_t)d_256B);   // not in paper
  printf("\"GPU cudaMalloc 2MB\": %llu,\n", (u64)(uintptr_t)d_2MB);     // not in paper
  printf("\"GPU cudaMalloc 1GB\": %llu,\n", (u64)(uintptr_t)d_1GB);     // not in paper
  printf("\"CPU env variables\": %llu,\n", (u64)(uintptr_t)getenv("PATH"));
  printf("\"CPU stack\": %llu,\n", (u64)(uintptr_t)&stack_var);
  printf("\"CPU global variables\": %llu,\n", (u64)(uintptr_t)&cpu_global);
  printf("\"CPU shared memory\": %llu,\n", (u64)(uintptr_t)shm);
  printf("\"CPU heap (16B size)\": %llu,\n", (u64)(uintptr_t)heap16);
  printf("\"CPU CUDA library\": %llu,\n", (u64)(uintptr_t)cuda_lib);
  printf("\"CPU glibc (system)\": %llu,\n", (u64)(uintptr_t)glibc_system);
  printf("\"CPU .text (main)\": %llu\n", (u64)(uintptr_t)&main);
  printf("}}\n");
  return 0;
}
