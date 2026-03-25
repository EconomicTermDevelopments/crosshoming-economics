from setuptools import setup, find_packages

setup(
    name='crosshoming-economics',
    version='1.0.0',
    description='Crosshoming computational framework',
    author='Economic Research Collective',
    license='MIT',
    packages=find_packages(),
    install_requires=['numpy>=1.20.0','pandas>=1.3.0','matplotlib>=3.5.0','scipy>=1.8.0'],
    python_requires='>=3.8',
)
