# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack.package import *


class IntelPvcOcloc(Package):
    """External ocloc bundle for PVC. The package version identifies the bundled IGC."""

    homepage = "https://github.com/intel/compute-runtime"
    has_code = False

    version("2.42.6")

    def install(self, spec, prefix):
        raise InstallError(
            "Register a working ocloc bundle as an external in packages.yaml"
        )
