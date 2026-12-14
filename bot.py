import asyncio
import random
import time
import os
import sys
import urllib.request

try:
    from telethon import TelegramClient, events
    from telethon.tl.types import Chat, Channel, MessageActionChatAddUser, MessageService
except ImportError:
    print("ثبّت telethon")
    sys.exit(1)

# ═══════════════════════════════════════════
API_ID    = int(os.environ.get("API_ID", 0))
API_HASH  = os.environ.get("API_HASH", "")
PHONE     = os.environ.get("PHONE", "")
SESSION   = "saqer_bot"

SESSION_URL = "https://raw.githubusercontent.com/hackerapp-hash/bot_py/main/saqer_bot.session"

if not os.path.exists(f"{SESSION}.session"):
    try:
        urllib.request.urlretrieve(SESSION_URL, f"{SESSION}.session")
        print("[INFO] Session loaded from GitHub", flush=True)
    except:
        print("[WARN] Could not load session", flush=True)

# ═══════════════════════════════════════════
PROMO = """📲 𝑺𝑨𝑸𝑬𝑹 | خدمات هكر واختراق #

# نقدم لك حلولاً تقنية سريعة وآمنة في عالم الاختراق والاسترجاع:

# اختراق الهواتف:
   - الوصول عن بعد (Remote Access)
   - عمل فورمات وحذف كل بيانات وملفات الهاتف عن بعد.
   - سحب بيانات وملفات من الهاتف عن بعد وبطرق سريه.

# إدارة الحسابات:
   - اختراق حسابات التواصل الاجتماعي
   - استرجاع حسابات مفقودة
   - تبنيد وغلق حسابات (بند)

# خدمات إضافية:
   - تبنيد وغلق مواقع وصفحات الويب
   - توفير وبيع بوتات وتطبيقات الاختراق والتجسس ع الهواتف عن بعد وبكل سريه.

# لماذا نحن؟
سرعة التنفيذ، سرية تامة، وأسعار مناسبه

📩 للطلب والاستفسار:
👉🏻 💻 @OX_U1

📢 تابع قناتنا لآخر العروض والخدمات:
👉🏻 @aoot2"""

total_replies = 0
group_set     = set()
last_reply    = {}
start_time    = time.time()


async def load_groups(client):
    groups = []
    dialogs = await client.get_dialogs(limit=1000)
    for d in dialogs:
        e = d.entity
        if isinstance(e, Chat):
            groups.append(e)
            group_set.add(e.id)
        elif isinstance(e, Channel) and not e.broadcast:
            groups.append(e)
            group_set.add(e.id)
    return groups


async def send_promo(client, chat):
    global total_replies
    cid = chat.id
    now = time.time()

    if cid in last_reply and now - last_reply[cid] < 5:
        return

    try:
        await client.send_message(chat, PROMO)
        total_replies += 1
        last_reply[cid] = now

        name = chat.title[:30] if hasattr(chat, 'title') else str(cid)
        elapsed = time.time() - start_time
        hours = elapsed / 3600
        print(f"[OK] [{total_replies}] {name} | {hours:.1f}h", flush=True)

    except Exception as e:
        err = str(e)
        if "Flood" in err or "flood" in err:
            print(f"[WAIT] Flood - 60s", flush=True)
            await asyncio.sleep(60)
            try:
                await client.send_message(chat, PROMO)
                total_replies += 1
                last_reply[cid] = now
                print(f"[OK] [{total_replies}] {chat.title[:30]}", flush=True)
            except:
                pass
        elif "Cannot send" in err or "write" in err.lower():
            pass
        else:
            print(f"[ERR] {str(e)[:50]}", flush=True)


async def initial_broadcast(client, groups):
    global total_replies
    total = len(groups)
    print(f"\n[INFO] Sending first ad to {total} groups...\n", flush=True)
    sent = 0
    fail = 0
    for i, g in enumerate(groups):
        try:
            await client.send_message(g, PROMO)
            sent += 1
            total_replies += 1
            last_reply[g.id] = time.time()
            print(f"[OK] [{sent}/{total}] {g.title[:35]}", flush=True)
        except Exception as e:
            fail += 1
            if "Flood" in str(e):
                print(f"[WAIT] Pause 60s...", flush=True)
                await asyncio.sleep(60)
                try:
                    await client.send_message(g, PROMO)
                    sent += 1
                    total_replies += 1
                    last_reply[g.id] = time.time()
                    print(f"[OK] [{sent}/{total}] {g.title[:35]}", flush=True)
                except:
                    fail += 1
            else:
                print(f"[SKIP] {g.title[:30]}", flush=True)
        await asyncio.sleep(random.uniform(3, 7))
        if (i + 1) % 15 == 0 and (i + 1) < total:
            pause = random.uniform(20, 40)
            print(f"[PAUSE] Rest {pause:.0f}s...\n", flush=True)
            await asyncio.sleep(pause)
    print(f"\n[DONE] Sent: {sent} | Failed: {fail}\n", flush=True)


async def stats_reporter(client):
    global total_replies
    while True:
        await asyncio.sleep(300)
        elapsed = time.time() - start_time
        hours = elapsed / 3600
        mins = elapsed / 60
        rate = total_replies / mins if mins > 0 else 0
        print(f"\n{'─' * 50}", flush=True)
        print(f"[STATS] Time: {hours:.1f}h | Replies: {total_replies} | Rate: {rate:.1f}/min | Groups: {len(group_set)}", flush=True)
        print(f"{'─' * 50}\n", flush=True)


async def keep_alive():
    try:
        from aiohttp import web

        async def health(request):
            return web.Response(text=f"OK | Replies: {total_replies} | Groups: {len(group_set)}")

        app = web.Application()
        app.router.add_get("/", health)
        port = int(os.environ.get("PORT", 10000))
        runner = web.AppRunner(app)
        await runner.setup()
        site = web.TCPSite(runner, "0.0.0.0", port)
        await site.start()
        print(f"[INFO] Health server on port {port}", flush=True)
    except:
        pass


async def main():
    print("=" * 50, flush=True)
    print("[START] SAQER Auto-Reply Bot", flush=True)
    print("=" * 50, flush=True)

    if not API_ID or not API_HASH:
        print("[ERROR] Set API_ID and API_HASH!", flush=True)
        return

    client = TelegramClient(SESSION, API_ID, API_HASH)

    if os.path.exists(f"{SESSION}.session"):
        print("[INFO] Using saved session", flush=True)
        await client.start()
    elif PHONE:
        print("[INFO] First login", flush=True)
        await client.start(phone=lambda: PHONE)
    else:
        print("[ERROR] No session and no PHONE!", flush=True)
        return

    me = await client.get_me()
    print(f"[LOGIN] {me.first_name} | +{me.phone}", flush=True)

    print("[SEARCH] Loading groups...", flush=True)
    groups = await load_groups(client)
    print(f"[FOUND] {len(groups)} groups\n", flush=True)

    if not groups:
        print("[ERROR] No groups found!", flush=True)
        return

    # ─── الإرسال الأولي ───
    await initial_broadcast(client, groups)

    # ─── المراقبة ───
    print("=" * 50, flush=True)
    print("[WATCH] Monitoring ALL groups for NEW messages", flush=True)
    print(f"[WATCH] Watching {len(group_set)} groups", flush=True)
    print("[WATCH] Will reply to EVERY new message", flush=True)
    print("=" * 50 + "\n", flush=True)

    asyncio.create_task(stats_reporter(client))

    # ═══════════════════════════════════════════
    #  المراقب الرئيسي — يلتقط كل رسالة جديدة
    # ═══════════════════════════════════════════
    @client.on(events.NewMessage(chats=list(group_set)))
    async def on_new_message(event):

        # تجاهل رسائل البوتات
        sender = await event.get_sender()
        if sender and getattr(sender, 'bot', False):
            return

        # تجاهل رسائلك أنت
        if event.out:
            return

        # تجاهل رسائل الخدمات (انضمام، تغيير اسم، إلخ)
        if event.action:
            return

        # تجاهل الوسائط فقط بدون نص (اختياري)
        # احذف السطور التالية إذا أردت الرد على كل شيء
        # if not event.text and not event.message:
        #     return

        chat = await event.get_chat()
        chat_name = chat.title[:30] if hasattr(chat, 'title') else str(chat.id)

        print(f"[NEW] Message in: {chat_name}", flush=True)

        # انتظار عشوائي طبيعي
        await asyncio.sleep(random.uniform(0.5, 2.0))

        # إرسال الإعلان
        await send_promo(client, chat)

    # ═══════════════════════════════════════════
    #  مراقب إضافي — يلتقط أي رسالة لم يلتقطها الأول
    # ═══════════════════════════════════════════
    @client.on(events.NewMessage)
    async def on_any_message(event):

        # فقط المجموعات المسجلة
        if event.chat_id not in group_set:
            return

        # تجاهل رسائلك
        if event.out:
            return

        # تجاهل البوتات
        sender = await event.get_sender()
        if sender and getattr(sender, 'bot', False):
            return

        # تجاهل الخدمات
        if event.action:
            return

        # تحقق إذا تم الرد recently
        cid = event.chat_id
        now = time.time()
        if cid in last_reply and now - last_reply[cid] < 10:
            return

        chat = await event.get_chat()
        chat_name = chat.title[:30] if hasattr(chat, 'title') else str(chat.id)

        print(f"[NEW] Message in: {chat_name}", flush=True)

        await asyncio.sleep(random.uniform(1.0, 3.0))
        await send_promo(client, chat)

    # تشغيل للأبد
    await keep_alive()
    await client.run_until_disconnected()


if __name__ == '__main__':
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(main())
    except KeyboardInterrupt:
        print(f"\n[STOP] Total replies: {total_replies}", flush=True)
    finally:
        loop.close()
