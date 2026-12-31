Installation with Spack
=======================

`Spack <https://spack.readthedocs.io>`_ builds SeisSol together with all libraries that it needs, without root access.
Spack itself knows SeisSol, too; this repository holds recipes that are newer than Spack's own,
and which take precedence over them once the repository has been added.

==================  ============================================================================================
``seissol``         SeisSol: version 1, the coming version 2, and ``master``
``easi``            material and stress files
``pumgen``          meshes for SeisSol, from Gmsh, Simmetrix, netCDF, …
``py-pspamm``       code generator for the kernels on CPUs
``py-tensorforge``  code generator for the kernels on GPUs
``seissol-env``     only the dependencies of SeisSol, see `below <Building SeisSol by hand_>`__
``seissol-utils``   tools around SeisSol, see `below <Tools_>`__
==================  ============================================================================================


Setup
-----

You need Spack 1.0 or newer.
(For an older Spack, check out the commit ``9bd8122`` of this repository; its recipes are not maintained any more.)

.. code-block:: bash

  git clone --depth 1 --branch v1.2.3 https://github.com/spack/spack.git
  . spack/share/spack/setup-env.sh

  spack repo add https://github.com/SeisSol/seissol-spack-aid.git

  # the compilers on your system, and what else can be taken from it
  spack compiler find
  spack external find

``spack repo list`` has to show ``spack_support`` before ``builtin`` now.
``spack repo update`` fetches newer recipes.

On a cluster, take at least the MPI library from the system,
and on a machine with GPUs also CUDA or ROCm:
``spack external find openmpi cuda`` finds what is in your path at the moment, e.g. from the loaded modules.
Everything else goes into ``packages.yaml`` (``spack config edit packages``), for instance

.. code-block:: yaml

  packages:
    mpi:
      buildable: false
    openmpi:
      externals:
      - spec: openmpi@5.0.8 +cuda
        prefix: /opt/openmpi/5.0.8


Installing SeisSol
------------------

Have a look at what Spack is going to build with ``spack spec`` first; it takes the same arguments as ``spack install``.

.. code-block:: bash

  # order 4, elastic, double precision
  spack install seissol@master

  # order 6 with attenuation, in single precision
  spack install seissol@master convergence_order=6 equations=viscoelastic precision=single

  # several configurations in one executable
  spack install seissol@master configs=elastic-o4-f32,viscoelastic-m3-o4-f32

  # for NVIDIA GPUs, here: Hopper
  spack install seissol@master precision=single +cuda cuda_arch=90

  # for AMD GPUs, here: MI250X
  spack install seissol@master precision=single +rocm amdgpu_target=gfx90a

  # for Intel GPUs, here: Data Center GPU Max (Ponte Vecchio); needs the oneAPI compilers
  spack install seissol@master precision=single +intel_gpu intel_gpu_arch=pvc %oneapi

  # the last release of version 1
  spack install seissol@1.3.2

  # any branch or commit; what follows the equality sign tells Spack which version it resembles
  spack install seissol@git.davschneller/release-2.0-backports=2.0.0
  spack install seissol@git.0123456789abcdef0123456789abcdef01234567=master

Afterwards, ``spack load seissol`` puts SeisSol into your path.

``spack info seissol`` lists all options.
They carry the names of SeisSol's `build parameters <https://seissol.readthedocs.io/en/latest/build-parameters.html>`_, in lower case.
A few remarks:

- Spack builds for the CPU on which it runs. For other nodes, add e.g. ``target=zen4`` or ``target=neoverse_v2``;
  ``spack arch --known-targets`` lists the names. SeisSol's ``HOST_ARCH`` follows from it.
- ``configs`` (only in ``master``) replaces ``equations``, ``convergence_order``, ``precision``, and ``number_of_mechanisms``.
  Spack sorts the configurations by their names. If a simulation uses more than one of them, name them in its parameter file.
- Version 1 needs a SYCL compiler for GPUs, next to CUDA or HIP: AdaptiveCpp (``sycl_backend=acpp``, the default),
  or oneAPI (``sycl_backend=oneapi``). Version 2 and ``master`` do without.
- Version 1 takes CUDA up to 12.8. This one does not support systems with glibc 2.41 or newer, and Spack refuses it there.
- ``gpu_codegen=gemmforge`` takes gemmforge and chainforge for the kernels on GPUs, instead of TensorForge.


Developing SeisSol
------------------

To build a copy of your own, with the dependencies from Spack:

.. code-block:: bash

  spack env create seissol
  spack env activate seissol
  spack add seissol@master convergence_order=6
  spack develop --path /path/to/SeisSol seissol@master
  spack install

After a change in the source code, ``spack install`` builds only what has changed.


Building SeisSol by hand
------------------------

``seissol-env`` installs the dependencies of ``master``, and leaves SeisSol itself to you.

.. code-block:: bash

  spack install seissol-env
  # or
  spack install seissol-env +cuda cuda_arch=90

  spack load seissol-env

  cd SeisSol
  cmake -S . -B build -DHOST_ARCH=hsw ...

Its options are ``asagi``, ``netcdf``, ``graph_partitioning_libs``, ``memkind``, ``libxsmm``,
``cuda``, ``rocm``, ``intel_gpu``, and ``tools`` (CMake and Python).
For all other versions, and for the environment in which Spack itself builds SeisSol, use

.. code-block:: bash

  spack install --only dependencies seissol@1.3.2
  spack build-env seissol@1.3.2 -- bash


Tools
-----

``seissol-utils`` installs rconv (converts kinematic sources), PUMGen, and Gmsh.
The options ``examples``, ``gmsh_gui``, and ``paraview`` add SeisSol's examples, the graphical interface of Gmsh, and ParaView.
``viewrec`` adds the viewer for the seismograms of the receivers; it needs Qt 5, which takes long to build unless it comes from the system.
Gmsh comes without OpenCASCADE, which a few geometry files need (those with ``SetFactory("OpenCASCADE")``);
``spack install seissol-utils ^gmsh+opencascade`` adds it, and builds much longer.

.. code-block:: bash

  spack install seissol-utils +examples
  spack load seissol-utils
  ls $SEISSOL_EXAMPLES

For meshes alone, ``spack install pumgen`` is enough.


If something goes wrong
-----------------------

- Spack builds in the directory for temporary files of your system, which may be too small.
  Choose another one with ``spack config add "config:build_stage:[~/.spack/stage]"``.
- Variables such as ``LD_LIBRARY_PATH``, ``CPATH``, or ``LIBRARY_PATH`` from modules or from your ``.bashrc`` can get in the way of the builds.
  Load as few modules as possible, and avoid empty entries and ``.`` in these lists.
- The nodes on which you build may have no connection to the internet.
  ``spack fetch --dependencies seissol@master`` downloads everything in advance.
- The log of a failed build is shown at its end, and ``spack location --stage-dir <package>`` tells where its files are.
