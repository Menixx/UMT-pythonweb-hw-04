import argparse
from aiopath import AsyncPath
import asyncio
import aiofiles
import logging


async def parse_arguments():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source")
    parser.add_argument("--output")
    args = parser.parse_args()

    source, output = AsyncPath(args.source), AsyncPath(args.output)

    for path in (source, output):
        if not await path.exists():
            logging.warning("Path {path} does not exist")

    return source, output


async def read_folder(path: AsyncPath, output: AsyncPath):
    tasks = []

    async for item in path.iterdir():
        if await item.is_dir():
            tasks.append(read_folder(item, output))
        else:
            tasks.append(copy_file(item, output))

    await asyncio.gather(*tasks)


async def copy_file(file: AsyncPath, output: AsyncPath):
    ext = "".join(file.suffixes)[1:] or "no_ext"
    sub_dir = output / ext
    await sub_dir.mkdir(exist_ok=True)

    target_file = sub_dir / file.name

    try:
        async with aiofiles.open(file, "rb") as src:
            async with aiofiles.open(target_file, "wb") as trgt:
                data = await src.read()
                await trgt.write(data)
    except Exception:
        logging.warning("failed to copy {file}")


async def main():
    source, output = await parse_arguments()
    await read_folder(source, output)


if __name__ == "__main__":
    logging.basicConfig(level=logging.DEBUG, format="%(asctime)s %(message)s")

    asyncio.run(main())
