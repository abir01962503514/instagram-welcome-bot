# Another Family - Instagram GC Welcome Bot (Python)

Py system. Config file diye bot chalabe. GC te new member add hole auto welcome dibe.

## config.txt - kalle jevabe chilo, ovabei

`config.txt.example` ke copy kore `config.txt` banao. Protteke line e ekta kore:

```
Line 1: bot er username   (jei ID te bot boshabe)
Line 2: oi ID er password
Line 3: owner er username (jake bot ta dibe)
Line 4: GC er nam         (Another Family)
```

Example:
```
my_bot_account
my_bot_password
mahir_username
Another Family
```

**Password kokhono GitHub e / chat e dibe na.**

## Bot ta ki kore?

1. Bot account diye Instagram e login kore
2. 60 sec por por `Another Family` GC ta check kore
3. Notun member dekhlei ei message ta pathay:

> 𓆩♡𓆪 welcome to Another Family, @username 𓆩♡𓆪
> new member, new vibe ✨
> stay chill, stay sweet, this family is yours now 🤍

Prothom bar chalu korle ager member der ke welcome dibe na, sudhu tarpor jara join korbe tader ke dibe.

## Local e chalao

```bash
pip install -r requirements.txt
cp config.txt.example config.txt
# config.txt e tomar username / password / owner bosao
python bot.py
```

2FA / challenge asle terminal e code / app e approve korte hobe.

## Render e deploy

1. Ei folder ta GitHub e upload koro
   - **Kintu `config.txt` GitHub e dibe na.** Sudhu `config.txt.example` dibe.
2. Render Dashboard > New > Web Service > repo select koro
3. Build Command: `pip install -r requirements.txt`
   Start Command: `python bot.py`
4. Environment tab e add koro (config.txt er bodle Render e egulo use hobe):
   - `BOT_USERNAME` = bot account er username
   - `BOT_PASSWORD` = bot account er password
   - `OWNER_USERNAME` = owner er username
   - `GC_NAME` = `Another Family`
5. Deploy koro.

> Render free plan e 15 min inactive thakle service ghumiye jete pare. Tai bot majhe majhe late reply dite pare.

## Age koronio

1. Alada ekta bot account banao, main personal account diye bot chalabe na.
2. Bot account ke `Another Family` GC te add koro.
3. Owner keo GC te thakte hobe.

## Files

- `bot.py` - main bot
- `config.txt.example` - config er format, ekhane asol password bosabe na
- `requirements.txt` - instagrapi
- `render.yaml` - Render Blueprint
