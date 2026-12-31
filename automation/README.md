# Daily posting

Once a day, GitHub takes the first storyboard in `queue/`, makes the video and
uploads it to your YouTube channel. The storyboard then moves to `posted/`.
Nothing is uploaded until you connect YouTube, and an empty queue posts nothing.

## Connect YouTube (once)

1. In [Google Cloud Console](https://console.cloud.google.com/), create a project
   and enable **YouTube Data API v3**.
2. Set up the OAuth consent screen as **External**, then publish the app so its
   status is **In production**. In testing, sign-ins expire after seven days.
3. Create an OAuth client of type **Desktop app** and download its JSON file.
   Never commit this file.
4. On your own computer, run:

   ```bash
   pip install google-auth-oauthlib
   python3 automation/get_token.py path/to/client_secret.json
   ```

   Choose the channel you want to post to. Google warns that the app is
   unverified, because it is your own.
5. In this repository, open **Settings → Secrets and variables → Actions** and
   add three secrets: `YT_CLIENT_ID`, `YT_CLIENT_SECRET` and `YT_REFRESH_TOKEN`.

## Go public

Uploads are **private** at first, so you can check them. When you are happy,
add an Actions *variable* called `YOUTUBE_PRIVACY` with the value `public`.

## Everyday use

- **Add a video:** put a storyboard with an `upload` title and description in
  `queue/`. Files go out in name order. The queue is public, like the repository.
- **Preview the next one:** Actions → Daily Short → Run workflow. A manual run
  makes the video for you to download and never uploads it.
- **Change the time:** edit the `cron` line in the workflow. It is in UTC, and
  GitHub can start late.
- **Pause:** Actions → Daily Short → Disable workflow.
- **After a failed upload:** check YouTube Studio, then move the storyboard from
  `posted/` back to `queue/` if the video is not there.

Uploads are labelled as not made for kids and as containing AI-generated media.
