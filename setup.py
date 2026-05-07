from setuptools import setup, find_packages

setup(
    name="voicegibber",
    version="1.0.0",
    description="A lightweight game character gibberish/mumble voice synthesis engine",
    long_description=open("README.md", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
    author="VoiceGibber",
    license="MIT",
    url="https://github.com/voicegibber/voicegibber",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[],
    extras_require={
        "dev": [],
    },
    entry_points={
        "console_scripts": [
            "voicegibber=voicegibber.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Multimedia :: Sound/Audio :: Synthesis",
        "Topic :: Games/Entertainment",
        "Operating System :: OS Independent",
    ],
)
