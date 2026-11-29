import onecode


def run():
    name = onecode.text_input("name", "World", label="Your name")
    onecode.Logger.info(f"Hello {name}!")


if __name__ == "__main__":
    onecode.main(run)
