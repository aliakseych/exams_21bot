<br> <img src="misc/images/banner.png" alt="21 Exams logo" width=100%/>

## About
[21 Exams](https://exam_21bot.t.me) is a Telegram bot for [School 21](https://21-school.uz) students, which is used to
prepare for test-based exams, such as DO_ex (DevOps exam) and C_t (C test exam).


## How to run locally

1. Firstly, copy .env.sample to .env and edit it, filling all values (I used *nano* just as example. Also, you
can leave DB parameters the same, because it's only available locally)

    ```
    cp .env.sample .env 
    nano .env
    ```
   **SECURITY NOTE**<br>
   Exposing container to localhost means other devices on the same Layer 2 network may access the service, but I
   personally don't think that it's too much of an issue for right now<br><br>

2. Then, you can run it via docker, commands for which I've packed in [rundev.sh](rundev.sh) bash script
    ```
    ./rundev.sh
    ```

3. App is now running in polling mode to Telegram BotAPI server, and will handle new requests
4. Tests are added via SQL based Database (manually with SQL requests, at least for now), which is also accessible
on http://127.0.0.1:5432
