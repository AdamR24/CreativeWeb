# Binary Analysis Web App

## Description

The aim of the app is to analyse Windows PE (x64) binaries, and compare them against other public uploaded binaries, 
and private ones saved to your account. While I am primarily targetting reverse engineers with this tool, I aim to make
the basic features accessible for less experienced users.

## Architecture

![Arch.png](Arch.png)

### Python Libraries Used
| Name          | Purpose                                                          |
|:--------------|:-----------------------------------------------------------------|
| tornado       | Webserver/HTTP requests                                          |
| tortoise-orm  | Communication with mariadb                                       |
| argon2-cffi   | Password hashing                                                 |
| redis-py      | Communication with redis                                         |
| colorama      | Colored console output                                           |
| msgspec       | Fast json parsing/validation                                     |
| python_dotenv | Loading .env files and putting them in the environment variables |

## UI/UX

I am currently trying to decide between a terminal style, or a cyberpunk style aesthetic. While I believe a terminal
style interface may suit the project better, it is also likely to be less user friendly, which is why I am still considering
alternatives.

## Major Features/MVP

| Name                  | Reason                                                       |
|:----------------------|:-------------------------------------------------------------|
| Basic analysis engine | Core functionality                                           |
| Basic frontend        | Interface to interact with analysis engine, unstyled for MVP |
| Logins                | Assessment requirement + allows testing of more features     |

## Anticipated Challenges

The main challenge I anticipate is presenting the analysis data in a creative way - ideally not just a grid
of tables and graphs. I don't expect any challenges on the technical side. 

## Experiments

I have used SvelteKit in the past in personal projects, and the S2b assessment. I have also used SQL numerous times in
the past, this is not a technology stack I am unfamiliar with. While I have not used the Virustotal API I intend
to use, it is a straightforward API, either uploading a file or providing a file hash. 

## Learning Points

While I don't believe I have learned anything technical as it has been technologies I am already familiar with and
use often, working with PE files in Python is not something i've done before, and it's been interesting seeing the 
differences compared to working with them in C++.