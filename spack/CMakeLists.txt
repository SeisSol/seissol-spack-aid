cmake_minimum_required(VERSION 3.5)
project(seissol-spack-support NONE)

# afterwards: spack repo add <prefix>/spack_repo/spack_support
install(DIRECTORY spack_repo
        DESTINATION .
        PATTERN "__pycache__" EXCLUDE)
