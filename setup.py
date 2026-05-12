from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="bioagent",
    version="0.1.0",
    author="Yigen Feng, Zhejun Xu, Sihan Feng",
    author_email="yigen.feng0707@gmail.com",
    description="An AI-Powered Research Agent for Bioinformatics",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yigenfeng/bioagent",
    package_dir={"": "src"},
    packages=find_packages(where="src"),
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Topic :: Scientific/Engineering :: Bio-Informatics",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
    python_requires=">=3.10",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "bioagent=bioagent.main:main",
        ],
    },
)
