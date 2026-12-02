# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack_repo.builtin.build_systems.cmake import CMakePackage

from spack.package import *


class C3d(CMakePackage):
    """Image processing and conversion tool based on ITK."""

    homepage = "https://github.com/pyushkevich/c3d"
    git = "https://github.com/pyushkevich/c3d.git"
    url = "https://github.com/pyushkevich/c3d/archive/refs/tags/v1.3.0.tar.gz"

    license("GPL-3.0-or-later")

    version("1.3.0", sha256="bd45482247fa4ac5ab98b3a775b5438390671e3e224a42f73967904b3895050d")

    depends_on("c", type="build")  # generated
    depends_on("cxx", type="build")  # generated

    depends_on("itk")

    def patch(self):
        # ITK 5.4 headers use C++17, but c3d sets the standard to C++11.
        if self.spec.satisfies("^itk@5.4:"):
            filter_file(
                "SET(CMAKE_CXX_STANDARD 11)",
                "SET(CMAKE_CXX_STANDARD 17)",
                "CMakeLists.txt",
                string=True,
            )
            # Use the scoped enum for the invalid orientation sentinel.
            filter_file(
                r"(?<!:)\b(?:itk::SpatialOrientation::)?ITK_COORDINATE_ORIENTATION_INVALID\b",
                "itk::SpatialOrientation::ValidCoordinateOrientationFlags::"
                "ITK_COORDINATE_ORIENTATION_INVALID",
                "adapters/PrintImageInfo.cxx",
                "adapters/SwapDimensions.cxx",
            )

    def cmake_args(self):
        return [
            self.define("CONVERT3D_USE_ITK_REMOTE_MODULES", False),
            # ITK uses IN_LIST, which c3d's CMake minimum leaves disabled.
            self.define("CMAKE_POLICY_DEFAULT_CMP0057", "NEW"),
        ]
