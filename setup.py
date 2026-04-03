from setuptools import setup, find_packages

setup(
    name="carboneval",
    version="0.1.0",
    description="A benchmark for evaluating LLM-driven C++ code optimization",
    author="William",
    url="https://github.com/taiwanfifi/CarbonEval",
    packages=find_packages(),
    python_requires=">=3.8",
    license="MIT",
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Science/Research",
        "Topic :: Software Development :: Compilers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
    ],
)
