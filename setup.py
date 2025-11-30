from setuptools import setup, find_packages

setup(
    name = 'Data_ingestion',
    version =  '0.1',
    packages = find_packages(exclude =['Tests*']),
    license = 'n/a',
    description='Data ingestion package',
    long_description=open('README.md').read(),
    install_requires=['pandas','sqlalchemy'],
    url= '',
    author='Kevin Kirui',
    author_email = 'kirui01kevin@gmail.com'
)