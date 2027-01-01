# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)


from spack_repo.builtin.build_systems.cmake import CMakePackage

from spack.package import *


class Pumgen(CMakePackage):
    """PUMGen - A mesh converter to the PUML format, as used in SeisSol."""

    homepage = "https://github.com/SeisSol/PUMGen/wiki/How-to-compile-PUMGen"
    git = "https://github.com/SeisSol/PUMGen.git"
    version("master", branch="master", submodules=True)
    version(
        "1.2.1", tag="v1.2.1", commit="4ef859ee7f513b358bbf34f8879f3f6e9b1038f5", submodules=True
    )
    version(
        "1.2.0", tag="v1.2.0", commit="662398c4834ecdae1dcc09f6ef511871ca1d2942", submodules=True
    )
    version(
        "1.1.3", tag="v1.1.3", commit="6518bc6269a847b1d947f095eb04ec73af43ede0", submodules=True
    )
    version(
        "1.1.2", tag="v1.1.2", commit="4e2cd979ca697e525ae9888aa218d97bee24915f", submodules=True
    )
    version(
        "1.1.1", tag="v1.1.1", commit="ad3d0f22edfdb72713ef7bb42a41251fa7275bd8", submodules=True
    )
    version(
        "1.0.1", tag="v1.0.1", commit="13d1e1f41e3cdcb1d3c94f1870f003778e5f0ce0", submodules=True
    )
    maintainers("Thomas-Ulrich", "davschneller", "vikaskurapati")
    variant(
        "with_simmetrix",
        default=False,
        description="Use Simmetrix libraries, embedding mesh generation with Simmetrix in PUMGen",
    )
    variant("netcdf", default=False, description="Read meshes in netCDF files", when="@1.1:")
    variant(
        "easi",
        default=False,
        description="Build pumgen-sizefield, which takes the mesh size from the velocities in an "
        "easi file (always on with Simmetrix)",
        when="@1.2:",
    )

    depends_on("c", type="build")
    depends_on("cxx", type="build")
    depends_on("cmake@3.13:", type="build")

    depends_on("mpi")
    # simmetrix (e.g. @2024.0-240616) currently does not
    # have a precompiled libSimPartitionWrapper-openmpi5.a
    depends_on("openmpi@:4", when="+with_simmetrix ^[virtuals=mpi] openmpi")

    depends_on("hdf5@1.10: +shared +threadsafe +hl +mpi")
    depends_on("netcdf-c +shared +mpi", when="+netcdf")
    depends_on("simmetrix-simmodsuite", when="+with_simmetrix")

    with when("@1.0.1"):
        depends_on("pumi +int64 +zoltan ~fortran", when="~with_simmetrix")
        depends_on(
            "pumi +int64 simmodsuite=base +zoltan ~fortran ~simmodsuite_version_check",
            when="+with_simmetrix",
        )
        depends_on("zoltan@3.83 +parmetis+int64 ~fortran +shared")

    depends_on("easi@1.7.1: +asagi jit=lua", when="+with_simmetrix")
    depends_on("easi@1.7.1: +asagi jit=lua", when="+easi")

    def cmake_args(self):
        args = [
            self.define_from_variant("SIMMETRIX", "with_simmetrix"),
            self.define_from_variant("NETCDF", "netcdf"),
            self.define_from_variant("EASI", "easi"),
            self.define("BUILD_TESTING", self.run_tests),
        ]
        if "simmetrix-simmodsuite" in self.spec:
            mpi_id = self.spec["mpi"].name + self.spec["mpi"].version.up_to(1).string
            args.append("-DSIM_MPI=" + mpi_id)
            args.append("-DSIMMETRIX_ROOT=" + self.spec["simmetrix-simmodsuite"].prefix)
        return args
