import datetime
import os
from enum import IntEnum
from colorama import Fore
from app.utils.Singleton import Singleton

class LogLevel(IntEnum):
    DEBUG = 0
    INFO = 1
    WARN = 2
    ERROR = 3

class Logger(metaclass=Singleton):
    def __init__(self):
        self.level = LogLevel.INFO
        os.makedirs("logs", exist_ok=True)
        filename = datetime.datetime.now().strftime('%Y-%m-%d-%H-%M-%S.txt')
        self.file = open(f"logs/{filename}", "w")

    def setLevel(self, level):
        match level:
            case "DEBUG":
                self.level = LogLevel.DEBUG
            case "INFO":
                self.level = LogLevel.INFO
            case "WARN":
                self.level = LogLevel.WARN
            case "ERROR":
                self.level = LogLevel.ERROR
            case _:
                self.level = LogLevel.INFO

    def output(self, text):
        self.file.write(text)
        print(text)

    def debug(self, text):
        if self.level <= LogLevel.DEBUG:
            self.output(f"[{Fore.LIGHTMAGENTA_EX}{datetime.datetime.now().strftime('%Y-%m-%d-%H-%M-%S')}/DEBUG{Fore.RESET}] - {Fore.LIGHTMAGENTA_EX}{text}{Fore.RESET}\n")

    def info(self, text):
        if self.level <= LogLevel.INFO:
            self.output(f"[{Fore.LIGHTBLUE_EX}{datetime.datetime.now().strftime('%Y-%m-%d-%H-%M-%S')}/INFO{Fore.RESET}] - {Fore.LIGHTBLUE_EX}{text}{Fore.RESET}\n")

    def warn(self, text):
        if self.level <= LogLevel.WARN:
            self.output(f"[{Fore.LIGHTYELLOW_EX}{datetime.datetime.now().strftime('%Y-%m-%d-%H-%M-%S')}/WARN{Fore.RESET}] - {Fore.LIGHTYELLOW_EX}{text}{Fore.RESET}\n")

    def error(self, text):
        if self.level <= LogLevel.ERROR:
            self.output(f"[{Fore.LIGHTRED_EX}{datetime.datetime.now().strftime('%Y-%m-%d-%H-%M-%S')}/ERROR{Fore.RESET}] - {Fore.LIGHTRED_EX}{text}{Fore.RESET}\n")