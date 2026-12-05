from setuptools import find_packages, setup

package_name = 'arm_gui'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='bti5a',
    maintainer_email='yehab0745@gmail.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
      entry_points={
        'console_scripts': [
          'arm_gui = arm_gui.arm_gui_node:main',
       ],
    },
)
