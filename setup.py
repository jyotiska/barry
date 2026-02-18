#!/usr/bin/env python

from pathlib import Path

from setuptools import setup


BASE_DIR = Path(__file__).parent.resolve()
README = (BASE_DIR / "README.md").read_text(encoding="utf-8")


setup(
    name="barry",
    version="0.1.0",
    description="All-rounder command line tool against spreadsheets",
    long_description=README,
    long_description_content_type="text/markdown",
    author="Jyotiska Khasnabish",
    author_email="jyotiska123@gmail.com",
    url="https://github.com/jyotiska/barry",
    project_urls={
        "Source": "https://github.com/jyotiska/barry",
        "Issues": "https://github.com/jyotiska/barry/issues",
    },
    license="MIT",
    packages=["barry"],
    entry_points={
        "console_scripts": [
            "barry = barry:main",
        ],
    },
    python_requires=">=3.9",
    install_requires=[
        "pandas>=1.5.0",
        "requests>=2.28.0",
        "openpyxl>=3.1.0",
        "xlrd>=2.0.1",
        "xlwt>=1.3.0",
    ],
    extras_require={
        "test": [
            "pytest>=8.0.0",
            "pytest-cov>=5.0.0",
        ]
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Environment :: Console",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Libraries",
        "Topic :: Utilities",
    ],
    keywords="csv xls xlsx excel json convert spreadsheet",
)
