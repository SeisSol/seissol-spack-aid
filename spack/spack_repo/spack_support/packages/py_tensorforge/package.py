# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)


from spack_repo.builtin.build_systems.python import PythonPackage

from spack.package import *


class PyTensorforge(PythonPackage):
    """Code generator for small batched tensor contraction kernels on GPUs"""

    homepage = "https://github.com/SeisSol/TensorForge"
    git = "https://github.com/SeisSol/TensorForge.git"

    maintainers("davschneller", "Thomas-Ulrich")

    license("MIT")

    # (there is no release yet)
    version("master", branch="master")

    depends_on("python@3.10:", type=("build", "run"))
    depends_on("py-setuptools@77:", type="build")
    depends_on("py-wheel", type="build")

    depends_on("py-numpy", type=("build", "run"))
    depends_on("py-pyyaml", type=("build", "run"))
