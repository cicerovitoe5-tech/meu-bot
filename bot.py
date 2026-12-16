import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

# ===== COLOQUE SEUS DADOS AQUI "
TOKEN = "9141305502:AAFSD8oW25VIhUsEWTeQeTZ5pXlCSiUP5B4"
ADMIN_ID = 9156951893
LINK_GRUPO = "https://t.me/+OjjDu2HTflNlOTE5"

# Links do Pushin Pay - cola os 3 links que você criar lá
LINK_7 = "https://app.pushinpay.com.br/service/pay/a37a14c0-5b67-44fa-8f05-32c4f1e7a85d"
LINK_15 = "https://app.pushinpay.com.br/service/pay/a37a1502-4ce5-4193-b802-cf045ed4d40f"
LINK_VITALICIO = "https://app.pushinpay.com.br/service/pay/a37a1554-4922-446d-9aac-351fde1869cd"
# ===================================

esperando_comprovante = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    teclado = [
        [InlineKeyboardButton("✅ Tenho +18 anos", callback_data="maior")],
        [InlineKeyboardButton("❌ Sou menor de 18", callback_data="menor")],
    ]
    await update.message.reply_text(
        "🔞 *ATENÇÃO - CONTEÚDO +18*\n\n"
        "Este bot é exclusivo para maiores de 18 anos.\n"
        "Você confirma que tem 18 anos ou mais?",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(teclado)
    )

async def botoes(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id

    if query.data == "menor":
        await query.edit_message_text("❌ Este conteúdo é apenas para maiores de 18 anos.")
        return

    if query.data == "maior":
        teclado = [
            [InlineKeyboardButton("🔥 7 DIAS - R$ 9,99", callback_data="plano_7")],
            [InlineKeyboardButton("⭐ 15 DIAS - R$ 15,99", callback_data="plano_15")],
            [InlineKeyboardButton("👑 VITALÍCIO - R$ 24,99", callback_data="plano_vitalicio")],
        ]
        await query.edit_message_text(
            "✅ *Acesso liberado! Escolha seu plano:*\n\n"
            "🔥 *7 dias* - R$ 9,99\n"
            "⭐ *15 dias* - R$ 15,99\n"
            "👑 *Vitalício* - R$ 24,99\n\n"
            "Pagamento via Pix, liberação rápida.",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(teclado)
        )
        return

    planos = {
        "plano_7": ("7 DIAS", "9,99", LINK_7),
        "plano_15": ("15 DIAS", "15,99", LINK_15),
        "plano_vitalicio": ("VITALÍCIO", "24,99", LINK_VITALICIO),
    }

    if query.data in planos:
        nome, valor, link = planos[query.data]
        esperando_comprovante[user_id] = nome
        teclado = [[InlineKeyboardButton("💳 PAGAR AGORA", url=link)]]
        await query.edit_message_text(
            f"Você escolheu: *{nome} - R$ {valor}*\n\n"
            f"Clique no botão abaixo para pagar:\n\n"
            f"1. Pague no valor exato\n"
            f"2. Tire print do comprovante\n"
            f"3. Mande o print aqui mesmo\n\n"
            f"Após a confirmação, você recebe o acesso.",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(teclado)
        )
        return

    if query.data.startswith("aprovar_"):
        cliente_id = int(query.data.split("_")[1])
        plano = esperando_comprovante.get(cliente_id, "Acesso")
        await context.bot.send_message(
            chat_id=cliente_id,
            text=f"✅ *Pagamento aprovado!*\n\nSeu acesso *{plano}* foi liberado.\n\n👉 Entre aqui: {LINK_GRUPO}\n\nBom aproveito! 🔥",
            parse_mode="Markdown"
        )
        await query.edit_message_text(f"✅ Cliente {cliente_id} aprovado - Plano {plano}")
        return

    if query.data.startswith("reprovar_"):
        cliente_id = int(query.data.split("_")[1])
        await context.bot.send_message(chat_id=cliente_id, text="❌ Pagamento não confirmado. Verifique o comprovante e tente novamente.")
        await query.edit_message_text(f"❌ Cliente {cliente_id} reprovado.")

async def receber_comprovante(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    plano = esperando_comprovante.get(user.id, "Não informado")
    teclado = [
        [InlineKeyboardButton("✅ APROVAR", callback_data=f"aprovar_{user.id}")],
        [InlineKeyboardButton("❌ REPROVAR", callback_data=f"reprovar_{user.id}")],
    ]
    await context.bot.send_message(
        chat_id=ADMIN_ID,
        text=f"💰 *Novo pagamento!*\n\n👤 Cliente: {user.first_name} (@{user.username})\n🆔 ID: {user.id}\n📦 Plano: {plano}",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(teclado)
    )
    await update.message.forward(chat_id=ADMIN_ID)
    await update.message.reply_text("📩 Comprovante enviado! Aguarde a confirmação, geralmente liberamos em poucos minutos.")

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(botoes))
app.add_handler(MessageHandler(filters.PHOTO | filters.Document.ALL | filters.TEXT, receber_comprovante))
app.run_polling()
