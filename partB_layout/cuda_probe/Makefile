# Blackwell consumer (RTX 50xx) is sm_120; "native" picks whatever GPU is installed.
ARCH ?= native
aslr_probe: aslr_probe.cu
	nvcc -O2 -arch=$(ARCH) -o $@ $< -ldl
clean:
	rm -f aslr_probe
