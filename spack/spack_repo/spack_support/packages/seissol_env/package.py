# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)


from spack_repo.builtin.build_systems.bundle import BundlePackage
from spack_repo.builtin.build_systems.cuda import CudaPackage
from spack_repo.builtin.build_systems.rocm import ROCmPackage

from spack.package import *


class SeissolEnv(BundlePackage, CudaPackage, ROCmPackage):
    """The dependencies of SeisSol's master, for those who build SeisSol by hand.

    The package seissol builds SeisSol itself, too, and knows its older versions.
    """

    homepage = "https://www.seissol.org"

    maintainers("davschneller", "Thomas-Ulrich")

    version("develop")

    variant("asagi", default=True, description="ASAGI for material input")
    variant("netcdf", default=True, description="netCDF, for ASAGI's and other files")
    variant(
        "graph_partitioning_libs",
        default="parmetis",
        description="graph partitioning library for mesh partitioning",
        values=("none", "parmetis", "ptscotch", "parhip"),
        multi=True,
    )
    variant("memkind", default=False, description="memkind, for hbw memory support")
    variant("libxsmm", default=True, description="LIBXSMM's generator", when="target=x86_64:")
    variant("intel_gpu", default=False, description="Code generation for Intel GPUs")
    variant("tools", default=True, description="CMake, pkg-config, and Python with all it needs")

    depends_on("mpi")
    depends_on("hdf5 +shared +threadsafe +hl +mpi")
    depends_on("netcdf-c@4.6: +shared +mpi", when="+netcdf")

    depends_on("asagi +mpi +mpi3", when="+asagi")
    depends_on("easi@1.7.1: jit=lua")
    depends_on("easi ~asagi", when="~asagi")
    depends_on("easi +asagi", when="+asagi")
    depends_on("yaml-cpp@0.6.2:")
    depends_on("eigen@3.4:")

    with when("graph_partitioning_libs=parmetis"):
        depends_on("parmetis +int64 +shared")
        depends_on("metis +int64 +shared")
    depends_on(
        "scotch +mpi +mpi_thread +shared +threads +int64", when="graph_partitioning_libs=ptscotch"
    )
    depends_on("kahip", when="graph_partitioning_libs=parhip")

    depends_on("numactl", when="platform=linux")
    depends_on("memkind", when="+memkind target=x86_64:")

    depends_on("libxsmm@=1.17 +generator", when="+libxsmm")
    depends_on("py-pspamm")

    with when("+cuda"):
        depends_on("cuda@12.4:")
        for _mpi in ("openmpi", "mpich", "mvapich-plus"):
            depends_on(f"{_mpi} +cuda", when=f"^[virtuals=mpi] {_mpi}")

    with when("+rocm"):
        depends_on("hip@6.3:")
        depends_on("roctracer-dev")
        for _mpi in ("openmpi@5:", "mpich", "mvapich-plus"):
            depends_on(f"{_mpi} +rocm", when=f"^[virtuals=mpi] {_mpi}")

    for _gpu in ("cuda", "rocm", "intel_gpu"):
        depends_on("py-tensorforge", when=f"+{_gpu}")

    with when("+tools"):
        depends_on("cmake@3.25.2:")
        depends_on("pkgconfig")
        depends_on("python@3.10:")
        depends_on("py-numpy@1.20:")
        depends_on("py-setuptools")
