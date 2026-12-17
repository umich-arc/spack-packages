# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack_repo.builtin.build_systems.autotools import AutotoolsPackage

from spack.package import *


class Fakeroot(AutotoolsPackage):
    """Run commands with simulated root ownership and file permissions."""

    homepage = "https://salsa.debian.org/clint/fakeroot"
    url = "https://deb.debian.org/debian/pool/main/f/fakeroot/fakeroot_1.37.1.1.orig.tar.gz"

    license("GPL-3.0-or-later")

    version("1.37.1.1", sha256="86b0b75bf319ca42e525c098675b6ed10a06b76e69ec9ccf20ef5e03883b3a14")

    depends_on("c", type="build")

    def patch(self):
        # Some Linux hosts provide capset in libc but lack the libcap development
        # headers. The kernel header provides the types used by the wrapper.
        filter_file(
            "#include <sys/capability.h>",
            "#include <sys/capability.h>\n#elif defined(__linux__)\n#include <linux/capability.h>",
            "libfakeroot.c",
            "libfakeroot_time64.c",
            string=True,
        )

    def configure_args(self):
        return ["--with-ipc=sysv"]

    def test_fakeroot(self):
        """Check that a child process sees an effective UID of zero."""
        fakeroot = Executable(self.prefix.bin.fakeroot)
        assert fakeroot("id", "-u", output=str).strip() == "0"
