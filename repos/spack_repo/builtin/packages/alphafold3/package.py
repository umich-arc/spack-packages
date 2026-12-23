# Adapted from the AlphaFold 3 Dockerfile, Copyright 2024 DeepMind Technologies Limited.
# SPDX-License-Identifier: Apache-2.0

import shlex

from spack_repo.builtin.build_systems.generic import Package

from spack.package import *


class Alphafold3(Package):
    """AlphaFold 3 structure prediction software. Model parameters and sequence
    databases are supplied separately. Request parameters directly from Google
    and follow the upstream WEIGHTS_TERMS_OF_USE.md.
    """

    homepage = "https://github.com/google-deepmind/alphafold3"
    url = "https://github.com/google-deepmind/alphafold3/archive/refs/tags/v3.0.5.tar.gz"

    license("Apache-2.0")
    version("3.0.5", sha256="886434c1181355af2f8756e5bbe534dceeb4842d63e21f2f8d59862277fb11cd")

    variant("volta", default=False, description="Use XLA settings for compute capability 7.x")

    depends_on("c", type="build")
    depends_on("cxx", type="build")
    depends_on("gmake", type="build")
    depends_on("git", type="build")
    depends_on("python", type=("build", "run"))
    depends_on("py-uv@0.13.4:", type="build")
    depends_on("cuda@12.9", type=("build", "run"))
    depends_on("zlib-api")
    depends_on("zstd", type=("build", "run"))

    # Keep the application-specific patches isolated from other HMMER users.
    resource(
        name="hmmer",
        url="http://eddylab.org/software/hmmer/hmmer-3.4.tar.gz",
        sha256="ca70d94fd0cf271bd7063423aabb116d42de533117343a9b27a65c17ff06fbf3",
        placement="hmmer-3.4",
    )

    def install(self, spec, prefix):
        patch_cmd = which("patch", required=True)
        for name in ("jackhmmer_seq_limit", "easel_fast_fasta_parsing", "jackhmmer_parallel_fasta"):
            patch_cmd("-p0", "--batch", "-i", join_path("docker", name + ".patch"))

        with working_dir("hmmer-3.4"):
            configure("--prefix=" + prefix)
            make()
            make("install")
            with working_dir("easel"):
                make("install")

        # uv sync and the upstream CMake build require network access.
        venv = prefix.libexec.venv
        uv = Executable(spec["py-uv"].prefix.bin.uv)
        uv.add_default_env("UV_PROJECT_ENVIRONMENT", str(venv))
        uv.add_default_env("UV_LINK_MODE", "copy")
        uv.add_default_env("UV_COMPILE_BYTECODE", "1")
        uv.add_default_env("UV_CACHE_DIR", join_path(self.stage.path, "uv-cache"))
        uv("venv", "--python", spec["python"].command.path, str(venv))
        uv("sync", "--frozen", "--all-groups", "--no-editable")
        Executable(venv.bin.build_data)()

        install("run_alphafold.py", prefix.libexec)
        launcher = prefix.bin.run_alphafold
        with open(launcher, "w") as script:
            script.write("#!/bin/sh\n")
            script.write('export PATH=%s:"$PATH"\n' % shlex.quote(str(prefix.bin)))
            script.write(
                'exec %s %s "$@"\n'
                % (
                    shlex.quote(str(venv.bin.python)),
                    shlex.quote(join_path(prefix.libexec, "run_alphafold.py")),
                )
            )
        set_executable(launcher)

    def setup_run_environment(self, env):
        flags = (
            "--xla_disable_hlo_passes=custom-kernel-fusion-rewriter"
            if "+volta" in self.spec
            else "--xla_gpu_enable_triton_gemm=false"
        )
        env.set("XLA_FLAGS", flags)
        env.set("XLA_PYTHON_CLIENT_PREALLOCATE", "true")
        env.set("XLA_CLIENT_MEM_FRACTION", "0.95")
