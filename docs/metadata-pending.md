# YouTube metadata: restore plan (user approved 2026-12-29 22:14)
Put titles, descriptions and tags aimed at children back: python3 docs/restore_queue.py 0 10, then 10 10, 20 10, 30 3. Windsor.ai account 290457, youtube_update_video_details, 10 writes a day (reset 15:00 Vietnam time), one write per video. Do NOT use metadata_queue.py directly.
DONE (30/12/2026, entries 0-9): uofJDdgrKOI, E-3F_cpSlYI, JN9pDsBApKY, Oy_5gLMzZ9k, cc79q2S8Ebs, VSzAdo6s3hk, C9rZwdYiLTg, xL3tCsgXND8, lasyQXjATXs, oksQ5E-rOM4
DONE (31/12/2026, entries 10-19): BX2I_jbtli4, XcYJ--0pj10, jQe8O4csUPo, jEAVn-IyGpQ, mqB1Pes4r1E, ra3YFuzrcoM, FvTwVyvNqJc, ke77hSSWtTQ, molx4NZc374, cqsouUqM0jo (kept the user's own descriptions on BX2I, jQe8, jEAV, FvTw)
FIX: cqsouUqM0jo got default_audio_language 'vi' by YouTube's rule; set it to 'en' in the 1/1 batch. When a video has no audio language, always pass default_audio_language='en'.
NEXT: restore_queue.py 20 10 (1/1), 30 3 (2/1).
Monkey's Party (nA2F5jpgskQ, private): do NOT retitle; it is replaced by a new upload "Peekaboo Animals!" (docs/lulo_party_youtube.md).

- 1/1/2027 15:03: FIRST add the 18 tags to RlFkMPxS1ZE (user asked 09:29; quota was 0). Batch 3 at 15:12 then has 9 writes left: set cqsouUqM0jo audio language en + 8 queue entries, the rest on 2/1.
