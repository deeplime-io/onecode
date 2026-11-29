import onecode as oc


def preprocess():
    df = oc.csv_reader("csv", "input_test.csv")

    if df is not None:
        col_X = oc.dropdown('Column X', 'x', options='$csv$.columns', multiple=False)

        # line commented to test and ensure it is not interpreted by OneCode
        # multi = oc.dropdown('XYZ', 'ni', options='$csv$.columns', multiple=True)

        oc.Logger.info(f'selected column is: {col_X}')
        oc.Logger.info(f'Max of selected column is: {df[col_X].max()}')

    oc.Logger.info(oc.file_output('My CSV', 'test.csv'))

    return 0
