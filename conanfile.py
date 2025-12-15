from conan import ConanFile
from conan.tools.cmake import CMake, CMakeToolchain, cmake_layout
from conan.tools.files import get, copy, mkdir, collect_libs
from conan.tools.scm import Git
from conan.errors import ConanException, ConanInvalidConfiguration
import os, shutil


class AsconConanRecipe(ConanFile):
    name = "schc-full-sdk"
    version = "1.0.0-beta"
    license = "Apache 2.0"
    url = "https://gitlab.com/lab-schc/sdk/full-sdk"
    description = "SCHC Full SDK implementation in C (RFC 8724 and RFC8824)"
    topics = ("schc", "compression", "fragmentation", "adaptation layer")
    settings = "os", "arch", "compiler", "build_type"
    package_type = "library"
    user = "dochkas"
    channel = "stable"

    options = {
        "fPIC": [True, False],
        "shared": [True, False],
    }

    default_options = {
        "fPIC": True,
        "shared": False,
    }

    # TODO: Save the archive
    def source(self):
        git = Git(self)
        git.clone("https://gitlab.com/lab-schc/sdk/full-sdk.git", target=self.source_folder, args=("--recursive", ))

    def config_options(self):
        if self.settings.os == "Windows":
            del self.options.fPIC

    def config(self):
        if self.options.shared:
            self.options.rm_safe("fPIC")

    def layout(self):
        cmake_layout(self)

    def generate(self):
        tc = CMakeToolchain(self)
        tc.generate()

    def build(self):
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def package(self):
        # License
        copy(self, "LICENSE", dst=self.package_folder, src=self.source_folder)

        # Headers
        headers = [
            (os.path.join(self.source_folder, "comp", "include"), "schccomp.h"),
            (os.path.join(self.build_folder, "gcc-native"), "*.h")
        ]
        include_dst = os.path.join(self.package_folder, "include", "schc_sdk")
        for header in headers:
            copy(self, header[1], dst=include_dst, src=header[0], keep_path=False)

        # Libraries
        lib_dst = os.path.join(self.package_folder, "lib")
        patterns = ("*.a", ) if not self.options.shared else ("*.so*", )
        for pattern in patterns:
            copy(self, pattern, dst=lib_dst, src=self.build_folder, keep_path=False)

    def package_info(self):
        self.cpp_info.libs = collect_libs(self)