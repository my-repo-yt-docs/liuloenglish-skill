# YouTube metadata: restore plan (user approved 2026-12-29 22:14)
Put titles, descriptions and tags aimed at children back: python3 docs/restore_queue.py 0 10, then 10 10, 20 10, 30 3. Windsor.ai account 290457, youtube_update_video_details, 10 writes a day (reset 15:00 Vietnam time), one write per video. Do NOT use metadata_queue.py directly.
DONE (30/12/2026, entries 0-9): uofJDdgrKOI, E-3F_cpSlYI, JN9pDsBApKY, Oy_5gLMzZ9k, cc79q2S8Ebs, VSzAdo6s3hk, C9rZwdYiLTg, xL3tCsgXND8, lasyQXjATXs, oksQ5E-rOM4
DONE (31/12/2026, entries 10-19): BX2I_jbtli4, XcYJ--0pj10, jQe8O4csUPo, jEAVn-IyGpQ, mqB1Pes4r1E, ra3YFuzrcoM, FvTwVyvNqJc, ke77hSSWtTQ, molx4NZc374, cqsouUqM0jo (kept the user's own descriptions on BX2I, jQe8, jEAV, FvTw)
FIX: cqsouUqM0jo got default_audio_language 'vi' by YouTube's rule; set it to 'en' in the 1/1 batch. When a video has no audio language, always pass default_audio_language='en'.
DONE (1/1/2027 15:10, one write each): RlFkMPxS1ZE tags; entries 20-27: dDcpZW6Tu28, 3fRgXR-Mq-E, e42Y_k9KVek, 7Qv07m6Mku0, CHXHlEp7qAI, b116CEZ867g, mUMHw-xziKU, yGizviOZrIU (kept the user's own descriptions on dDcp, 7Qv0, yGiz); cqsouUqM0jo audio language en. The 15:12 trigger of 1/1 is therefore already done.
Monkey's Party (nA2F5jpgskQ, private): do NOT retitle; replaced by RlFkMPxS1ZE.
DONE (2/1/2027 15:15, entries 28-32): emoBzTqV9xo (title + tags; kept the user's own description), p34kgbwcknc title, qTk5r8OvT2Q description hashtag (tags were already there), tYh0PFzc67o, EpLP2RxDu48 title. RlFkMPxS1ZE verified: 18 tags live. ALL 33 ENTRIES DONE - nothing pending.
