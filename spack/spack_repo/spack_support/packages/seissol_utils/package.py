# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)


from spack_repo.builtin.build_systems.cmake import CMakePackage

from spack.package import *


class SeissolUtils(CMakePackage):
    """Tools for the work with SeisSol: rconv (kinematic sources), PUMGen and Gmsh (meshes),
    viewrec (seismograms), and the examples.
    """

    homepage = "https://www.seissol.org"
    git = "https://github.com/SeisSol/SeisSol.git"

    maintainers("davschneller", "Thomas-Ulrich")

    license("BSD-3-Clause")

    version("develop", branch="master", submodules=True)

    variant("examples", default=False, description="Fetch SeisSol's examples")
    variant("gmsh_gui", default=False, description="Gmsh with its graphical interface")
    variant(
        "viewrec",
        default=False,
        description="The viewer for the receivers' seismograms (needs Qt 5, a long build)",
    )
    variant("paraview", default=False, description="ParaView for visualization")

    resource(
        name="examples",
        git="https://github.com/SeisSol/Examples.git",
        branch="master",
        when="+examples",
        placement="examples",
    )

    # only rconv has to be built
    root_cmakelists_dir = "preprocessing/science/rconv"

    depends_on("c", type="build")
    depends_on("cxx", type="build")
    depends_on("pkgconfig", type="build")

    depends_on("eigen@3.4")
    depends_on("hdf5@1.10: +shared +threadsafe +hl +mpi")
    depends_on("netcdf-c@4.6: +shared +mpi")
    # rconv includes projects.h, which PROJ 6 has removed
    depends_on("proj@4.9:5")

    with default_args(type="run"):
        depends_on("pumgen")
        depends_on("gmsh +hdf5 +metis +netgen ~med ~fltk", when="~gmsh_gui")
        depends_on("gmsh +hdf5 +metis +netgen ~med +fltk", when="+gmsh_gui")
        depends_on("paraview +hdf5 +qt", when="+paraview")
        with when("+viewrec"):
            depends_on("python@3:")
            depends_on("py-numpy")
            depends_on("py-scipy")
            depends_on("py-matplotlib backend=qt5agg")

    @run_after("install")
    def install_tools(self):
        if self.spec.satisfies("+viewrec"):
            install_tree("postprocessing/visualization/receiver", self.prefix.viz.receiver)
        if self.spec.satisfies("+examples"):
            install_tree("examples", self.prefix.examples)

    def setup_run_environment(self, env: EnvironmentModifications) -> None:
        if self.spec.satisfies("+viewrec"):
            env.prepend_path("PATH", self.prefix.viz.receiver.bin)
        if self.spec.satisfies("+examples"):
            env.set("SEISSOL_EXAMPLES", self.prefix.examples)
