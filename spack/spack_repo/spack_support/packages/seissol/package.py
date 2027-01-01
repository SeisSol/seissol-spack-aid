# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)


from spack_repo.builtin.build_systems.cmake import CMakePackage
from spack_repo.builtin.build_systems.cuda import CudaPackage
from spack_repo.builtin.build_systems.rocm import ROCmPackage

from spack.package import *


class Seissol(CMakePackage, CudaPackage, ROCmPackage):
    """SeisSol - A scientific software for the numerical simulation
    of seismic wave phenomena and earthquake dynamics.
    """

    homepage = "https://www.seissol.org"
    git = "https://github.com/SeisSol/SeisSol.git"

    maintainers("Thomas-Ulrich", "davschneller", "vikaskurapati")

    license("BSD-3-Clause")

    # What is said about version 2 below holds for the coming 2.0.0 (@2.0) and for master (@2.1:).
    # Until 2.0.0 is there, its branch builds with
    #   seissol@git.davschneller/release-2.0-backports=2.0.0
    version("master", branch="master", submodules=True)
    # we cannot use the tar.gz file because it does not contain submodules
    version(
        "1.3.2", tag="v1.3.2", commit="20334d02af9c539a9cf7cc4cd03c3e2622104aea", submodules=True
    )
    version(
        "1.3.1", tag="v1.3.1", commit="9d35b989749d031132c8820b45b003ecc00e985a", submodules=True
    )
    version(
        "1.3.0", tag="v1.3.0", commit="91377508af4412914d707b04481f8b678b1c4044", submodules=True
    )
    version(
        "1.2.0", tag="v1.2.0", commit="2057e6e81965e0789128c6d177592800bcf956e1", submodules=True
    )
    version(
        "1.1.4", tag="v1.1.4", commit="6d301757378ad8446173e0a12c095a695a708aaf", submodules=True
    )
    version(
        "1.1.3", tag="v1.1.3", commit="01ae1b127fcc6f766b819d2e797df6a3547d730a", submodules=True
    )
    version(
        "1.1.2", tag="v1.1.2", commit="71002c1c1498ebd6f50a954731da68fa4f9d436b", submodules=True
    )
    version(
        "1.0.1", tag="v1.0.1", commit="9b1b0ec970af4ad79a155c63035234b660838476", submodules=True
    )

    depends_on("cxx", type="build")
    depends_on("c", type="build")
    depends_on("fortran", type="build", when="@:1.0")
    depends_on("fortran", type="build", when="@:2.0 equations=poroelastic")

    variant("asagi", default=True, description="Use ASAGI for material input")
    variant(
        "convergence_order",
        default="4",
        description="polynomial degree plus one",
        values=tuple(str(v) for v in range(2, 9)),
        multi=False,
    )
    variant(
        "precision",
        default="double",
        description="float numerical precision",
        values=("single", "double"),
        multi=False,
    )
    variant(
        "equations",
        default="elastic",
        description="equation set used",
        values=(
            "elastic",
            "anisotropic",
            "poroelastic",
            "viscoelastic2",
            conditional("acoustic", "viscoelastic", when="@2:"),
            conditional("viscoacoustic", when="@2.1:"),
        ),
        multi=False,
    )
    variant(
        "number_of_mechanisms", default="3", description="number of mechanisms for viscoelasticity"
    )
    variant(
        "configs",
        default="none",
        description="build several configurations into one executable, e.g. "
        "elastic-o4-f64,viscoelastic-m3-o4-f64; replaces the equations, the order, the precision, "
        "and the number of mechanisms",
        multi=True,
        when="@2.1:",
    )

    # the defaults of SeisSol
    for _versions, _rule, _points in (("@:2.0", "stroud", "nb"), ("@2.1:", "dunavant", "sq")):
        variant(
            "dr_quad_rule",
            default=_rule,
            description="dynamic rupture quadrature rule",
            values=("stroud", "dunavant"),
            multi=False,
            when=_versions,
        )
        variant(
            "plasticity_method",
            default=_points,
            description="points at which the plasticity is computed",
            values=("nb", "ip", conditional("sq", when="@2.1:")),
            multi=False,
            when=_versions,
        )

    variant("netcdf", default=True, description="Enable Netcdf")
    variant(
        "graph_partitioning_libs",
        default="parmetis",
        description="graph partitioning library for mesh partitioning",
        values=("none", "parmetis", "ptscotch", "parhip"),
        multi=True,
    )
    variant("memkind", default=False, description="Use memkind library for hbw memory support")

    # the generators for the kernels on the CPU
    _gemm_tools = ("LIBXSMM_JIT", "PSpaMM", "MKL", "OpenBLAS", "BLIS", "Eigen")
    for _target, _default, _tools in (
        ("x86_64", "LIBXSMM,PSpaMM", ("LIBXSMM", *_gemm_tools)),
        ("aarch64", "PSpaMM", _gemm_tools),
        ("ppc64le", "Eigen", _gemm_tools),
        ("riscv64", "Eigen", _gemm_tools),
    ):
        variant(
            "gemm_tools_list",
            default=_default,
            description="gemm toolkit(s) for the (CPU) code generator",
            values=_tools,
            multi=True,
            when=f"target={_target}:",
        )

    # GPU options
    variant("intel_gpu", default=False, description="Compile for Intel GPUs")
    variant(
        "intel_gpu_arch",
        default="none",
        values=("none", "bdw", "skl", "pvc"),
        description="The Intel GPU to compile for",
        when="+intel_gpu",
    )

    for _gpu in ("cuda", "rocm", "intel_gpu"):
        with when(f"+{_gpu}"):
            variant(
                "sycl_backend",
                default="oneapi" if _gpu == "intel_gpu" else "acpp",
                description="SYCL compiler; version 1 needs one on all GPUs, for the dynamic "
                "rupture and the point sources",
                values=("acpp", "oneapi"),
                multi=False,
            )
            variant(
                "sycl_gemm",
                default=_gpu == "intel_gpu",
                description="Use SYCL for all kernels, and neither CUDA nor HIP",
            )
            variant(
                "gpu_codegen",
                default="tensorforge",
                description="code generator for the kernels on the GPU",
                values=(
                    "tensorforge",
                    "gemmforge",
                    *(("tinytc",) if _gpu == "intel_gpu" else ()),
                ),
                multi=False,
                when="@2:",
            )

    requires(
        "~cuda ~rocm ~intel_gpu",
        "+cuda",
        "+rocm",
        "+intel_gpu",
        policy="one_of",
        msg="You may either compile for one GPU backend, or for CPU.",
    )

    requires("+sycl_gemm", when="+intel_gpu", msg="Only SYCL supports Intel GPUs.")

    # GPU architecture requirements
    conflicts(
        "cuda_arch=none",
        when="+cuda",
        msg="A value for cuda_arch must be specified. Add cuda_arch=XX",
    )
    conflicts(
        "amdgpu_target=none",
        when="+rocm",
        msg="A value for amdgpu_target must be specified. Add amdgpu_target=XX",
    )
    conflicts(
        "intel_gpu_arch=none",
        when="+intel_gpu",
        msg="A value for intel_gpu_arch must be specified. Add intel_gpu_arch=XX",
    )

    # compilers
    conflicts(
        "%intel",
        when="@1.3.0",
        msg=(
            "The Intel compiler is not supported in v1.3.0. "
            "Please use e.g. gcc, oneapi, or a newer SeisSol."
        ),
    )
    conflicts("%intel", when="@2.1:", msg="The Intel compiler (classic) does not know C++20.")
    conflicts("%gcc@:8", when="@2.0")
    conflicts("%gcc@:9", when="@2.1:")

    depends_on("mpi")

    with when("+cuda"):
        for _mpi in ("openmpi", "mpich", "mvapich-plus"):
            depends_on(f"{_mpi} +cuda", when=f"^[virtuals=mpi] {_mpi}")

    with when("+rocm"):
        for _mpi in ("openmpi@5:", "mpich", "mvapich-plus"):
            depends_on(f"{_mpi} +rocm", when=f"^[virtuals=mpi] {_mpi}")

    # SYCL: version 1 needs it for all GPUs, version 2 only if it replaces CUDA and HIP
    for _gpu in ("cuda", "rocm", "intel_gpu"):
        for _condition in ("@:1", "@2: +sycl_gemm"):
            requires("%oneapi", when=f"{_condition} +{_gpu} sycl_backend=oneapi")
            _acpp = f"{_condition} +{_gpu} sycl_backend=acpp"
            if _gpu == "cuda":
                depends_on("hipsycl@0.9.3: +cuda", when=_acpp)
            elif _gpu == "rocm":
                for _target in ROCmPackage.amdgpu_targets:
                    depends_on(
                        f"hipsycl@23.10: +rocm amdgpu_target={_target}",
                        when=f"{_acpp} amdgpu_target={_target}",
                    )
            else:
                # TODO: extend as soon as level zero is available
                depends_on("hipsycl@develop", when=_acpp)
        depends_on("hipsycl@23.10:", when=f"@2: +sycl_gemm +{_gpu} sycl_backend=acpp")
        conflicts(
            "gpu_codegen=tensorforge",
            when=f"+sycl_gemm +{_gpu} sycl_backend=acpp",
            msg="Use gpu_codegen=gemmforge with AdaptiveCpp.",
        )
    # TODO: once adaptivecpp supports NVHPC, forward that (SYCL_USE_NVHPC)

    # with cuda 12 and llvm 14:15, we have the issue: "error: no template named 'texture"
    # https://github.com/llvm/llvm-project/issues/61340
    conflicts("^cuda@12", when="+cuda ^llvm@14:15")
    with when("+cuda"):
        depends_on("cuda@11:")
        # (version 1 links NVTX 2, which CUDA 12.9 has removed)
        depends_on("cuda@:12.8", when="@:1")
        depends_on("cuda@11.8:", when="@2.0")
        depends_on("cuda@12.2:", when="@2.1:")
        depends_on("cuda@12.4:", when="gpu_codegen=tensorforge")

    with when("+rocm"):
        depends_on("hip")
        depends_on("hip@6.0:", when="@2.0")
        depends_on("hip@6.3:", when="@2.1:")
        # for the profiling markers (roctx64)
        depends_on("roctracer-dev")

    # graph partitioning
    with when("graph_partitioning_libs=parmetis"):
        depends_on("parmetis +int64 +shared")
        depends_on("metis +int64 +shared")
    depends_on(
        "scotch +mpi +mpi_thread +shared +threads +int64", when="graph_partitioning_libs=ptscotch"
    )
    depends_on("kahip", when="graph_partitioning_libs=parhip")

    # input and output
    depends_on("hdf5 +shared +threadsafe +hl +mpi")
    depends_on("netcdf-c@4.6: +shared +mpi", when="+netcdf")

    # easi 1.5.0 to 1.7.0 compute a - b - c as a - (b - c), and older ones may write past the end
    # of an array: version 2 refuses them
    depends_on("easi@1.7.1: jit=lua")
    depends_on("easi ~asagi", when="~asagi")
    depends_on("easi +asagi", when="+asagi")
    depends_on("asagi +mpi +mpi3", when="+asagi")
    depends_on("asagi@:1.0.1", when="@:1 +asagi")
    depends_on("yaml-cpp@0.6.2:")
    depends_on("yaml-cpp@0.6.2", when="@:1.2")

    depends_on("eigen@3.4:")
    depends_on("eigen@3.4", when="@:1")
    depends_on("lapack", when="@:2.0 equations=poroelastic")

    # placement of threads and memory
    depends_on("numactl", when="platform=linux")
    depends_on("memkind", when="+memkind target=x86_64:")
    conflicts("+memkind", when="target=aarch64:")

    # GEMM libraries
    depends_on("intel-oneapi-mkl threads=none", when="gemm_tools_list=MKL")
    depends_on("blis threads=none", when="gemm_tools_list=BLIS")
    depends_on("openblas threads=none", when="gemm_tools_list=OpenBLAS")
    with when("gemm_tools_list=LIBXSMM_JIT"):
        depends_on("libxsmm@2:")
        depends_on("blas")
        conflicts("gemm_tools_list=LIBXSMM")

    # code generation for Intel GPUs that is linked as a library
    depends_on("tiny-tensor-compiler@0.3.1: +shared +sycl", when="gpu_codegen=tinytc")

    # build dependencies (code generation)
    with default_args(type="build"):
        # https://seissol.readthedocs.io/en/latest/build-dependencies.html
        depends_on("cmake@3.20:")
        depends_on("cmake@3.25.2:", when="@2: +cuda")
        depends_on("pkgconfig")

        depends_on("python@3.9:")
        depends_on("python@3.10:", when="@2.1:")
        depends_on("py-numpy@1.12:")
        depends_on("py-numpy@1.20:", when="@2:")
        depends_on("py-setuptools")
        # (Yateto takes pkg_resources from them, which setuptools 82 has removed)
        depends_on("py-setuptools@:81", when="@:1")

        depends_on("libxsmm@=1.17 +generator", when="gemm_tools_list=LIBXSMM")
        # (the functions that LIBXSMM 1.17 declares without parameters take none in C23, which is
        # the default from GCC 15 on)
        depends_on("libxsmm cflags='-std=gnu17'", when="gemm_tools_list=LIBXSMM %gcc@15:")
        depends_on("py-pspamm", when="gemm_tools_list=PSpaMM")

        depends_on("py-tensorforge", when="gpu_codegen=tensorforge")
        for _gpu in ("cuda", "rocm", "intel_gpu"):
            for _condition in (f"@:1 +{_gpu}", f"+{_gpu} gpu_codegen=gemmforge"):
                depends_on("py-gemmforge", when=_condition)
                depends_on("py-chainforgecodegen", when=_condition)

    @property
    def host_arch(self):
        """The name that SeisSol has for the CPU that Spack builds for."""
        # from the general CPUs to the special ones: the last one that the target fulfills counts
        names = [
            ("x86_64_v2", "wsm"),
            ("sandybridge", "snb"),
            ("x86_64_v3", "hsw"),
            ("mic_knl", "knl"),
            ("x86_64_v4", "skx"),
            ("zen2", "rome"),
            ("thunderx2", "thunderx2t99"),
            ("power9", "power9"),
            ("power9le", "power9"),
        ]
        if self.spec.satisfies("@1.1:"):
            names = [
                *names[:5],
                ("zen", "naples"),
                ("zen2", "rome"),
                ("zen3", "milan"),
                ("zen4", "bergamo"),
                ("aarch64", "neon"),
                ("neoverse_v1", "sve256"),
                ("neoverse_n2", "sve128"),
                ("neoverse_v2", "sve128"),
                ("olympus", "sve128"),
                ("a64fx", "a64fx"),
                ("m1", "apple-m1"),
                ("m2", "apple-m2"),
                *names[6:],
            ]
        if self.spec.satisfies("@2:"):
            names += [
                ("zen5", "turin"),
                ("m3", "apple-m3"),
                ("m4", "apple-m4"),
                ("power10", "power10"),
                ("power10le", "power10"),
            ]
        matches = [name for target, name in names if self.spec.target >= target]
        return matches[-1] if matches else "noarch"

    def flag_handler(self, name, flags):
        # LIBXSMM 2 includes math.h with __STRICT_ANSI__ undefined. The C++ library of newer GCCs
        # (seen with 15 and 16) does not compile that way, unless it has been included before.
        if name == "cxxflags" and self.spec.satisfies("gemm_tools_list=LIBXSMM_JIT %gcc@14:"):
            flags.append("-include cmath")
        return flags, None, None

    def cmake_args(self):
        spec = self.spec

        def values(variant):
            return spec.variants[variant].value if variant in spec.variants else ()

        args = [
            self.define("Python3_EXECUTABLE", spec["python"].command.path),
            self.define("HOST_ARCH", self.host_arch),
            self.define("GEMM_TOOLS_LIST", ",".join(values("gemm_tools_list")) or "Eigen"),
            self.define("GRAPH_PARTITIONING_LIBS", values("graph_partitioning_libs")),
            self.define("NUMA_AWARE_PINNING", spec.satisfies("platform=linux")),
            self.define_from_variant("ASAGI", "asagi"),
            self.define_from_variant("MEMKIND", "memkind"),
            self.define_from_variant("NETCDF", "netcdf"),
            self.define_from_variant("PLASTICITY_METHOD", "plasticity_method"),
            self.define_from_variant("DR_QUAD_RULE", "dr_quad_rule"),
        ]

        configs = values("configs")
        if configs and configs != ("none",):
            args.append(self.define("CONFIGS", configs))
        else:
            equations = values("equations")
            mechanisms = values("number_of_mechanisms") if equations.startswith("visco") else 0
            args += [
                self.define("EQUATIONS", equations),
                self.define("NUMBER_OF_MECHANISMS", mechanisms),
                self.define_from_variant("ORDER", "convergence_order"),
                self.define_from_variant("PRECISION", "precision"),
            ]

        if spec.satisfies("+cuda"):
            args += self.gpu_args("cuda", f"sm_{values('cuda_arch')[0]}")
        elif spec.satisfies("+rocm"):
            args += self.gpu_args("hip", values("amdgpu_target")[0])
        elif spec.satisfies("+intel_gpu"):
            args += self.gpu_args("oneapi", values("intel_gpu_arch"))

        return args

    def gpu_args(self, backend, arch):
        spec = self.spec

        sycl_backend = spec.variants["sycl_backend"].value
        if spec.satisfies("+sycl_gemm"):
            # (AdaptiveCpp was hipSYCL)
            acpp = "acpp" if spec.satisfies("@2:") else "hipsycl"
            backend = {"acpp": acpp, "oneapi": "oneapi"}[sycl_backend]

        native = backend in ("cuda", "hip")
        args = [
            self.define("DEVICE_BACKEND", backend),
            self.define("DEVICE_ARCH", arch),
            self.define("ENABLE_PROFILING_MARKERS", native),
            self.define("USE_GRAPH_CAPTURING", native and not spec.satisfies("^hip@:5.6")),
        ]
        if backend == "cuda" and spec.satisfies("@2:"):
            # Version 2 links NVTX 3, but includes the header of NVTX 2 by its name
            args.append(self.define("CMAKE_CUDA_FLAGS", f"-I{spec['cuda'].prefix.include.nvtx3}"))
        if spec.satisfies("@2:"):
            codegen = spec.variants["gpu_codegen"].value
            codegen = {"gemmforge": "gemmforge-chainforge"}.get(codegen, codegen)
            args.append(self.define("DEVICE_CODEGEN", codegen))
        elif spec.satisfies("@1.1:"):
            args.append(self.define("SYCL_CC", {"oneapi": "dpcpp"}.get(sycl_backend, "hipsycl")))
        return args

    def setup_run_environment(self, env: EnvironmentModifications) -> None:
        # for seissol-launch
        env.prepend_path("PATH", self.prefix.share)
