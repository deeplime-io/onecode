import onecode
from onecode import FileFilter


def pick_files():
    x = onecode.slider('my l\'slid 10', 2, min=1, step=1, max=6)

    onecode.Logger.info(f'w = {x * 10}')

    onecode.Logger.info(
        onecode.file_input(
            'my input',
            'README.md',
            types=[('MD', '*.md'), FileFilter.IMAGE],
            multiple=False,
            optional='$my_l_slid_10$ * 2 < 3'
        )
    )

    onecode.Logger.info(
        onecode.file_input(
            'my input 2',
            [['x.py', 'y.py']],
            types=[onecode.FileFilter.PYTHON],
            multiple=True,
            count='2 * $my_l_slid_10$'
        )
    )
