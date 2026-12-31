# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)


from spack_repo.builtin.build_systems.python import PythonPackage

from spack.package import *


class PyPspamm(PythonPackage):
    """Code Generator for Small Sparse Matrix Multiplication"""

    homepage = "https://github.com/SeisSol/PSpaMM/blob/master/README.md"
    git = "https://github.com/SeisSol/PSpaMM.git"

    maintainers("davschneller", "ravil-mobile")

    license("BSD-3-Clause")

    version("develop", branch="master")
    version("0.3.1", tag="v0.3.1", commit="553f62e5db4c907d0b04ee41727a88dd47f0e5a4")
    version("0.3.0", tag="v0.3.0", commit="ac78a76e518d21fbe06c8a4dbeae55aff236fb6a")
    version("0.2.3", tag="v0.2.3", commit="a21845ebd6aeaaf362f48ee15bbebbddccb84f8e")

    depends_on("py-numpy@1.14:", type=("build", "run"))
    depends_on("py-scipy@1:", type=("build", "run"))
    depends_on("py-setuptools", type="build")
    depends_on("py-wheel", type="build")

    def patch(self):
        # PyPI does not know this classifier, and setuptools refuses it wherever the package with
        # the list of all classifiers is installed
        filter_file(
            "OSI Approved :: BSD 3-Clause",
            "OSI Approved :: BSD License",
            "pyproject.toml",
            string=True,
        )

    def setup_run_environment(self, env: EnvironmentModifications) -> None:
        env.prepend_path("PATH", self.spec.prefix)
        env.prepend_path("PYTHONPATH", self.spec.prefix)
