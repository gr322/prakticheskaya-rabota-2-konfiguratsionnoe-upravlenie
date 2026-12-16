from .config import arguments


if __name__ == "__main__":
    for key, value in vars(arguments()).items():
        print(f"{key}={value}")
