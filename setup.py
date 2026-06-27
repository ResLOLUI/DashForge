"""Setup for DashForge."""

from setuptools import setup, find_packages

setup(
    name="dashforge",
    version="0.1.0",
    description="Real-time terminal monitoring dashboard",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    author="ResLOLUI",
    url="https://github.com/ResLOLUI/DashForge",
    packages=find_packages(),
    install_requires=[
        "psutil>=5.8.0",
        "rich>=13.0.0",
    ],
    python_requires=">=3.8",
    entry_points={
        "console_scripts": [
            "dashforge=main:main",
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: POSIX :: Linux",
        "Environment :: Console",
        "Topic :: System :: Monitoring",
    ],
)
