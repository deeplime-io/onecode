import onecode


def run():
    x = 0.5
    onecode.slider('slider', x, optional=True)

    return 0


if __name__ == "__main__":
    onecode.main(run)
