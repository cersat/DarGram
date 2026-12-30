#!/usr/bin/env python3
# Block catalog of DarGram automation. Generates the Java and C++ tables:
#   python3 blocks.py java > DarGramBlocks.java
#   python3 blocks.py cpp > dargram_automation_blocks.cpp
import sys

CATS = [
	# id, color, ru, en
	("events", 0xFFE6A800, "События", "Events"),
	("control", 0xFFFFAB19, "Управление", "Control"),
	("logic", 0xFF59C059, "Логика", "Logic"),
	("math", 0xFF2BA08C, "Математика", "Math"),
	("text", 0xFF4CB2D6, "Текст", "Text"),
	("vars", 0xFFFF7A33, "Переменные", "Variables"),
	("lists", 0xFFE8541E, "Списки", "Lists"),
	("message", 0xFF4C97FF, "Сообщение", "Message"),
	("send", 0xFF3D7DE0, "Действия", "Actions"),
	("chats", 0xFF8B5CF6, "Чаты", "Chats"),
	("users", 0xFFC054C0, "Люди", "People"),
	("notify", 0xFFFF5C8A, "Уведомления", "Notifications"),
	("time", 0xFF6C7BD9, "Время", "Time"),
	("system", 0xFF7D8595, "Система", "System"),
]

# Inputs: (name, type, default, menu)
# types: t text, n number, b boolean, m menu, v variable name, l list name
# menu: list of (key, ru, en)
# shapes: hat, stack, c, c2, cap, ccap, rep, bool
# plat: a = Android, d = Desktop
def B(id, cat, shape, ru, en, inputs=(), plat="ad", ru2="", en2=""):
	return dict(id=id, cat=cat, shape=shape, ru=ru, en=en, inputs=list(inputs), plat=plat, ru2=ru2, en2=en2)

UNITS = [("s", "секунд", "seconds"), ("m", "минут", "minutes"), ("h", "часов", "hours")]
YESNO_SETTINGS = [
	("keep_deleted", "сохранять удалённые", "keep deleted"),
	("edit_history", "хранить историю правок", "keep edit history"),
	("undo_send", "отмена отправки", "undo send"),
	("forward_no_author", "пересылать без автора", "forward without author"),
	("hide_stories", "скрывать истории", "hide stories"),
	("hide_premium", "скрывать Premium", "hide Premium"),
	("hide_folder_tabs", "скрывать вкладки папок", "hide folder tabs"),
	("show_ids", "показывать ID", "show IDs"),
	("confirm_sticker", "спрашивать перед стикером", "confirm stickers"),
	("confirm_gif", "спрашивать перед GIF", "confirm GIFs"),
	("confirm_voice", "спрашивать перед голосовым", "confirm voice messages"),
	("confirm_call", "спрашивать перед звонком", "confirm calls"),
	("word_filter", "фильтр слов", "word filter"),
	("compact_mode", "компактный режим", "compact mode"),
]
# Percent values mean the same on Android and Desktop, 100 is the look of Telegram.
VALUE_SETTINGS = [
	("font_size", "размер шрифта, %", "font size, %"),
	("bubble_width", "ширина пузырей, %", "bubble width, %"),
	("avatar_rounding", "скругление аватарок, %", "avatar rounding, %"),
	("word_filter_list", "слова для фильтра", "filter words"),
]
MEDIA = [
	("photo", "фото", "photo"), ("video", "видео", "video"), ("voice", "голосовое", "voice message"),
	("round", "кружок", "video message"), ("audio", "музыка", "music"), ("file", "файл", "file"),
	("sticker", "стикер", "sticker"), ("gif", "GIF", "GIF"), ("poll", "опрос", "poll"),
	("location", "геопозиция", "location"), ("contact", "контакт", "contact"),
]
CHAT = ("CHAT", "t", "", None)
WHERE = ("WHERE", "m", "input", [
	("input", "у поля ввода", "by the message field"), ("menu", "в меню чата", "in the chat menu"),
	("message", "в меню сообщения", "in the message menu")])

BLOCKS = [
	# Events
	B("ev_start", "events", "hat", "при запуске DarGram", "when DarGram starts"),
	B("ev_run", "events", "hat", "при ручном запуске", "when run manually"),
	B("ev_message", "events", "hat", "при новом сообщении", "when a message arrives"),
	B("ev_message_chat", "events", "hat", "при сообщении в чате {CHAT}", "when a message arrives in chat {CHAT}", [CHAT]),
	B("ev_message_text", "events", "hat", "при сообщении, где есть {TEXT}", "when a message contains {TEXT}", [("TEXT", "t", "", None)]),
	B("ev_private", "events", "hat", "при сообщении в личке", "when a private message arrives"),
	B("ev_outgoing", "events", "hat", "при отправке мной сообщения", "when I send a message"),
	B("ev_edited", "events", "hat", "при изменении сообщения", "when a message is edited"),
	B("ev_deleted", "events", "hat", "при удалении сообщения", "when a message is deleted"),
	B("ev_mention", "events", "hat", "когда меня упомянули", "when I am mentioned"),
	B("ev_every", "events", "hat", "каждые {N} {UNIT}", "every {N} {UNIT}", [("N", "n", "10", None), ("UNIT", "m", "m", UNITS)]),
	B("ev_daily", "events", "hat", "каждый день в {H} : {M}", "every day at {H} : {M}", [("H", "n", "9", None), ("M", "n", "0", None)]),
	B("ev_signal", "events", "hat", "когда получен сигнал {NAME}", "when I receive signal {NAME}", [("NAME", "t", "1", None)]),
	B("ev_command", "events", "hat", "при команде / {NAME}", "on command / {NAME}", [("NAME", "t", "test", None)]),
	B("ev_terminal", "events", "hat", "при команде {NAME} из терминала", "on command {NAME} from the terminal", [("NAME", "t", "test", None)], plat="d"),
	B("ev_button", "events", "hat", "при нажатии кнопки {NAME} {WHERE}", "when button {NAME} {WHERE} is pressed", [("NAME", "t", "DarGram", None), WHERE]),
	B("ev_button_chat", "events", "hat", "при нажатии кнопки {NAME} {WHERE} в чате {CHAT}", "when button {NAME} {WHERE} is pressed in chat {CHAT}", [("NAME", "t", "DarGram", None), WHERE, CHAT]),
	B("ev_app", "events", "hat", "когда DarGram {STATE}", "when DarGram is {STATE}", [("STATE", "m", "open", [("open", "открыт", "opened"), ("hidden", "свёрнут", "hidden")])]),

	# Control
	B("ctl_wait", "control", "stack", "ждать {N} секунд", "wait {N} seconds", [("N", "n", "1", None)]),
	B("ctl_repeat", "control", "c", "повторить {N} раз", "repeat {N} times", [("N", "n", "10", None)]),
	B("ctl_forever", "control", "ccap", "повторять всегда", "forever"),
	B("ctl_if", "control", "c", "если {COND} то", "if {COND} then", [("COND", "b", "", None)]),
	B("ctl_ifelse", "control", "c2", "если {COND} то", "if {COND} then", [("COND", "b", "", None)], ru2="иначе", en2="else"),
	B("ctl_wait_until", "control", "stack", "ждать, пока не {COND}", "wait until {COND}", [("COND", "b", "", None)]),
	B("ctl_until", "control", "c", "повторять, пока не {COND}", "repeat until {COND}", [("COND", "b", "", None)]),
	B("ctl_while", "control", "c", "пока {COND} повторять", "while {COND}", [("COND", "b", "", None)]),
	B("ctl_for", "control", "c", "для {VAR} от {A} до {B}", "for {VAR} from {A} to {B}", [("VAR", "v", "i", None), ("A", "n", "1", None), ("B", "n", "10", None)]),
	B("ctl_foreach", "control", "c", "для каждого {VAR} из списка {LIST}", "for each {VAR} in list {LIST}", [("VAR", "v", "item", None), ("LIST", "l", "list", None)]),
	B("ctl_break", "control", "stack", "выйти из цикла", "break loop"),
	B("ctl_cooldown", "control", "stack", "не чаще раза в {N} секунд", "at most once per {N} seconds", [("N", "n", "60", None)]),
	B("ctl_signal", "control", "stack", "отправить сигнал {NAME}", "send signal {NAME}", [("NAME", "t", "1", None)]),
	B("ctl_signal_value", "control", "stack", "отправить сигнал {NAME} со значением {VALUE}", "send signal {NAME} with value {VALUE}", [("NAME", "t", "1", None), ("VALUE", "t", "", None)]),
	B("ctl_signal_get", "control", "rep", "значение сигнала", "signal value"),
	B("ctl_script", "control", "stack", "{ACT} скрипт {NAME}", "{ACT} script {NAME}", [("ACT", "m", "on", [("on", "включить", "enable"), ("off", "выключить", "disable")]), ("NAME", "t", "", None)]),
	B("ctl_stop", "control", "cap", "остановить {WHAT}", "stop {WHAT}", [("WHAT", "m", "this", [("this", "этот скрипт", "this script"), ("all", "все скрипты", "all scripts")])]),

	# Logic
	B("lg_eq", "logic", "bool", "{A} = {B}", "{A} = {B}", [("A", "t", "", None), ("B", "t", "", None)]),
	B("lg_neq", "logic", "bool", "{A} ≠ {B}", "{A} ≠ {B}", [("A", "t", "", None), ("B", "t", "", None)]),
	B("lg_lt", "logic", "bool", "{A} < {B}", "{A} < {B}", [("A", "t", "", None), ("B", "t", "50", None)]),
	B("lg_gt", "logic", "bool", "{A} > {B}", "{A} > {B}", [("A", "t", "", None), ("B", "t", "50", None)]),
	B("lg_le", "logic", "bool", "{A} ≤ {B}", "{A} ≤ {B}", [("A", "t", "", None), ("B", "t", "50", None)]),
	B("lg_ge", "logic", "bool", "{A} ≥ {B}", "{A} ≥ {B}", [("A", "t", "", None), ("B", "t", "50", None)]),
	B("lg_and", "logic", "bool", "{A} и {B}", "{A} and {B}", [("A", "b", "", None), ("B", "b", "", None)]),
	B("lg_or", "logic", "bool", "{A} или {B}", "{A} or {B}", [("A", "b", "", None), ("B", "b", "", None)]),
	B("lg_not", "logic", "bool", "не {A}", "not {A}", [("A", "b", "", None)]),
	B("lg_true", "logic", "bool", "истина", "true"),
	B("lg_false", "logic", "bool", "ложь", "false"),
	B("lg_empty", "logic", "bool", "{A} пусто?", "{A} is empty?", [("A", "t", "", None)]),
	B("lg_number", "logic", "bool", "{A} — число?", "{A} is a number?", [("A", "t", "", None)]),
	B("lg_choose", "logic", "rep", "если {COND} то {A} иначе {B}", "if {COND} then {A} else {B}", [("COND", "b", "", None), ("A", "t", "", None), ("B", "t", "", None)]),

	# Math
	B("m_add", "math", "rep", "{A} + {B}", "{A} + {B}", [("A", "n", "", None), ("B", "n", "", None)]),
	B("m_sub", "math", "rep", "{A} − {B}", "{A} − {B}", [("A", "n", "", None), ("B", "n", "", None)]),
	B("m_mul", "math", "rep", "{A} × {B}", "{A} × {B}", [("A", "n", "", None), ("B", "n", "", None)]),
	B("m_div", "math", "rep", "{A} ÷ {B}", "{A} ÷ {B}", [("A", "n", "", None), ("B", "n", "", None)]),
	B("m_mod", "math", "rep", "остаток {A} ÷ {B}", "{A} mod {B}", [("A", "n", "", None), ("B", "n", "", None)]),
	B("m_pow", "math", "rep", "{A} в степени {B}", "{A} to the power {B}", [("A", "n", "2", None), ("B", "n", "3", None)]),
	B("m_round", "math", "rep", "округлить {A}", "round {A}", [("A", "n", "", None)]),
	B("m_func", "math", "rep", "{F} от {A}", "{F} of {A}", [("F", "m", "abs", [
		("abs", "модуль", "abs"), ("floor", "вниз", "floor"), ("ceil", "вверх", "ceiling"), ("sqrt", "корень", "sqrt"),
		("sin", "sin", "sin"), ("cos", "cos", "cos"), ("tan", "tan", "tan"), ("asin", "asin", "asin"),
		("acos", "acos", "acos"), ("atan", "atan", "atan"), ("ln", "ln", "ln"), ("log", "log", "log"),
		("exp", "e ^", "e ^"), ("pow10", "10 ^", "10 ^")]), ("A", "n", "", None)]),
	B("m_random", "math", "rep", "случайное от {A} до {B}", "pick random {A} to {B}", [("A", "n", "1", None), ("B", "n", "10", None)]),
	B("m_min", "math", "rep", "меньшее из {A} и {B}", "min of {A} and {B}", [("A", "n", "", None), ("B", "n", "", None)]),
	B("m_max", "math", "rep", "большее из {A} и {B}", "max of {A} and {B}", [("A", "n", "", None), ("B", "n", "", None)]),
	B("m_clamp", "math", "rep", "{A} в пределах от {B} до {C}", "{A} limited to {B} … {C}", [("A", "n", "", None), ("B", "n", "0", None), ("C", "n", "100", None)]),
	B("m_pi", "math", "rep", "π", "π"),
	B("m_fixed", "math", "rep", "{A} с {N} знаками после запятой", "{A} with {N} decimals", [("A", "n", "", None), ("N", "n", "2", None)]),

	# Text
	B("tx_join", "text", "rep", "соединить {A} {B}", "join {A} {B}", [("A", "t", "", None), ("B", "t", "", None)]),
	B("tx_letter", "text", "rep", "символ {N} из {T}", "letter {N} of {T}", [("N", "n", "1", None), ("T", "t", "", None)]),
	B("tx_length", "text", "rep", "длина {T}", "length of {T}", [("T", "t", "", None)]),
	B("tx_contains", "text", "bool", "{T} содержит {S}?", "{T} contains {S}?", [("T", "t", "", None), ("S", "t", "", None)]),
	B("tx_starts", "text", "bool", "{T} начинается с {S}?", "{T} starts with {S}?", [("T", "t", "", None), ("S", "t", "", None)]),
	B("tx_ends", "text", "bool", "{T} заканчивается на {S}?", "{T} ends with {S}?", [("T", "t", "", None), ("S", "t", "", None)]),
	B("tx_index", "text", "rep", "позиция {S} в {T}", "position of {S} in {T}", [("S", "t", "", None), ("T", "t", "", None)]),
	B("tx_count", "text", "rep", "сколько раз {S} в {T}", "count of {S} in {T}", [("S", "t", "", None), ("T", "t", "", None)]),
	B("tx_sub", "text", "rep", "часть {T} с {A} по {B}", "part of {T} from {A} to {B}", [("T", "t", "", None), ("A", "n", "1", None), ("B", "n", "3", None)]),
	B("tx_replace", "text", "rep", "заменить {A} на {B} в {T}", "replace {A} with {B} in {T}", [("A", "t", "", None), ("B", "t", "", None), ("T", "t", "", None)]),
	B("tx_case", "text", "rep", "{T} {MODE}", "{T} {MODE}", [("T", "t", "", None), ("MODE", "m", "upper", [("upper", "заглавными", "in upper case"), ("lower", "строчными", "in lower case"), ("title", "с заглавной", "capitalized")])]),
	B("tx_trim", "text", "rep", "{T} без пробелов по краям", "{T} trimmed", [("T", "t", "", None)]),
	B("tx_repeat", "text", "rep", "{T} повторить {N} раз", "{T} repeated {N} times", [("T", "t", "", None), ("N", "n", "2", None)]),
	B("tx_reverse", "text", "rep", "{T} задом наперёд", "{T} reversed", [("T", "t", "", None)]),
	B("tx_regex", "text", "bool", "{T} подходит под шаблон {RE}?", "{T} matches pattern {RE}?", [("T", "t", "", None), ("RE", "t", "", None)]),
	B("tx_regex_find", "text", "rep", "найти шаблон {RE} в {T}", "find pattern {RE} in {T}", [("RE", "t", "", None), ("T", "t", "", None)]),
	B("tx_regex_replace", "text", "rep", "заменить шаблон {RE} на {B} в {T}", "replace pattern {RE} with {B} in {T}", [("RE", "t", "", None), ("B", "t", "", None), ("T", "t", "", None)]),
	B("tx_newline", "text", "rep", "новая строка", "new line"),

	# Variables
	B("var_set", "vars", "stack", "задать {VAR} значение {VALUE}", "set {VAR} to {VALUE}", [("VAR", "v", "x", None), ("VALUE", "t", "0", None)]),
	B("var_change", "vars", "stack", "изменить {VAR} на {N}", "change {VAR} by {N}", [("VAR", "v", "x", None), ("N", "n", "1", None)]),
	B("var_get", "vars", "rep", "переменная {VAR}", "variable {VAR}", [("VAR", "v", "x", None)]),
	B("var_save", "vars", "stack", "сохранить {VAR} на устройстве", "save {VAR} on device", [("VAR", "v", "x", None)]),
	B("var_load", "vars", "stack", "загрузить {VAR} с устройства", "load {VAR} from device", [("VAR", "v", "x", None)]),

	# Lists
	B("ls_add", "lists", "stack", "добавить {V} в {LIST}", "add {V} to {LIST}", [("V", "t", "", None), ("LIST", "l", "list", None)]),
	B("ls_delete", "lists", "stack", "удалить элемент {N} из {LIST}", "delete item {N} of {LIST}", [("N", "n", "1", None), ("LIST", "l", "list", None)]),
	B("ls_clear", "lists", "stack", "очистить {LIST}", "delete all of {LIST}", [("LIST", "l", "list", None)]),
	B("ls_insert", "lists", "stack", "вставить {V} на место {N} в {LIST}", "insert {V} at {N} of {LIST}", [("V", "t", "", None), ("N", "n", "1", None), ("LIST", "l", "list", None)]),
	B("ls_replace", "lists", "stack", "заменить элемент {N} в {LIST} на {V}", "replace item {N} of {LIST} with {V}", [("N", "n", "1", None), ("LIST", "l", "list", None), ("V", "t", "", None)]),
	B("ls_split", "lists", "stack", "разбить {T} по {SEP} в {LIST}", "split {T} by {SEP} into {LIST}", [("T", "t", "", None), ("SEP", "t", ",", None), ("LIST", "l", "list", None)]),
	B("ls_sort", "lists", "stack", "отсортировать {LIST}", "sort {LIST}", [("LIST", "l", "list", None)]),
	B("ls_save", "lists", "stack", "сохранить список {LIST} на устройстве", "save list {LIST} on device", [("LIST", "l", "list", None)]),
	B("ls_load", "lists", "stack", "загрузить список {LIST} с устройства", "load list {LIST} from device", [("LIST", "l", "list", None)]),
	B("ls_item", "lists", "rep", "элемент {N} из {LIST}", "item {N} of {LIST}", [("N", "n", "1", None), ("LIST", "l", "list", None)]),
	B("ls_index", "lists", "rep", "номер {V} в {LIST}", "item # of {V} in {LIST}", [("V", "t", "", None), ("LIST", "l", "list", None)]),
	B("ls_length", "lists", "rep", "длина списка {LIST}", "length of {LIST}", [("LIST", "l", "list", None)]),
	B("ls_contains", "lists", "bool", "{LIST} содержит {V}?", "{LIST} contains {V}?", [("LIST", "l", "list", None), ("V", "t", "", None)]),
	B("ls_join", "lists", "rep", "склеить {LIST} через {SEP}", "join {LIST} with {SEP}", [("LIST", "l", "list", None), ("SEP", "t", ", ", None)]),
	B("ls_random", "lists", "rep", "случайный элемент {LIST}", "random item of {LIST}", [("LIST", "l", "list", None)]),

	# Message (current event)
	B("msg_text", "message", "rep", "текст сообщения", "message text"),
	B("cmd_text", "message", "rep", "текст после команды", "text after the command"),
	B("msg_chat", "message", "rep", "этот чат", "this chat"),
	B("msg_chat_title", "message", "rep", "название этого чата", "this chat title"),
	B("msg_id", "message", "rep", "id сообщения", "message id"),
	B("msg_sender", "message", "rep", "id отправителя", "sender id"),
	B("msg_sender_name", "message", "rep", "имя отправителя", "sender name"),
	B("msg_sender_username", "message", "rep", "username отправителя", "sender username"),
	B("msg_date", "message", "rep", "время отправки", "sent time"),
	B("msg_media", "message", "rep", "тип вложения", "attachment type"),
	B("msg_reply_text", "message", "rep", "текст сообщения, на которое ответили", "replied message text"),
	B("msg_is_out", "message", "bool", "сообщение моё?", "message is mine?"),
	B("msg_is_private", "message", "bool", "это личный чат?", "private chat?"),
	B("msg_is_group", "message", "bool", "это группа?", "group?"),
	B("msg_is_channel", "message", "bool", "это канал?", "channel?"),
	B("msg_is_bot", "message", "bool", "отправитель — бот?", "sender is a bot?"),
	B("msg_is_type", "message", "bool", "вложение — {TYPE}?", "attachment is {TYPE}?", [("TYPE", "m", "photo", MEDIA)]),
	B("msg_is_reply", "message", "bool", "это ответ?", "is a reply?"),
	B("msg_is_forward", "message", "bool", "сообщение переслано?", "is forwarded?"),

	# Actions with messages
	B("act_send", "send", "stack", "отправить {TEXT} в чат {CHAT}", "send {TEXT} to chat {CHAT}", [("TEXT", "t", "", None), CHAT]),
	B("act_send_silent", "send", "stack", "отправить без звука {TEXT} в чат {CHAT}", "send silently {TEXT} to chat {CHAT}", [("TEXT", "t", "", None), CHAT]),
	B("act_schedule", "send", "stack", "отправить {TEXT} в чат {CHAT} через {N} минут", "send {TEXT} to chat {CHAT} in {N} minutes", [("TEXT", "t", "", None), CHAT, ("N", "n", "60", None)]),
	B("act_send_file", "send", "stack", "отправить {KIND} {FILE} в чат {CHAT} с подписью {TEXT}", "send {KIND} {FILE} to chat {CHAT} with caption {TEXT}", [("KIND", "m", "photo", [("photo", "фото", "photo"), ("file", "файл", "file")]), ("FILE", "t", "", None), CHAT, ("TEXT", "t", "", None)]),
	B("act_reply", "send", "stack", "ответить {TEXT}", "reply {TEXT}", [("TEXT", "t", "", None)]),
	B("act_forward", "send", "stack", "переслать сообщение в чат {CHAT}", "forward message to chat {CHAT}", [CHAT]),
	B("act_edit", "send", "stack", "изменить текст сообщения на {TEXT}", "edit message text to {TEXT}", [("TEXT", "t", "", None)]),
	B("act_delete", "send", "stack", "удалить сообщение {MODE}", "delete message {MODE}", [("MODE", "m", "me", [("me", "у меня", "for me"), ("all", "у всех", "for everyone")])]),
	B("act_react", "send", "stack", "поставить реакцию {EMOJI}", "react with {EMOJI}", [("EMOJI", "t", "", None)]),
	B("act_pin", "send", "stack", "{ACT} сообщение", "{ACT} message", [("ACT", "m", "pin", [("pin", "закрепить", "pin"), ("unpin", "открепить", "unpin")])]),
	B("act_read", "send", "stack", "отметить чат {CHAT} прочитанным", "mark chat {CHAT} as read", [CHAT]),
	B("ui_input", "send", "stack", "написать {TEXT} в поле ввода", "put {TEXT} into the message field", [("TEXT", "t", "", None)]),
	B("ui_input_get", "send", "rep", "текст в поле ввода", "text in the message field"),

	# Chats
	B("chat_mute", "chats", "stack", "выключить звук чата {CHAT} на {N} минут", "mute chat {CHAT} for {N} minutes", [CHAT, ("N", "n", "60", None)]),
	B("chat_mute_forever", "chats", "stack", "выключить звук чата {CHAT} навсегда", "mute chat {CHAT} forever", [CHAT]),
	B("chat_unmute", "chats", "stack", "включить звук чата {CHAT}", "unmute chat {CHAT}", [CHAT]),
	B("chat_archive", "chats", "stack", "{ACT} чат {CHAT}", "{ACT} chat {CHAT}", [("ACT", "m", "archive", [("archive", "архивировать", "archive"), ("unarchive", "вернуть из архива", "unarchive")]), CHAT]),
	B("chat_pin", "chats", "stack", "{ACT} чат {CHAT} в списке", "{ACT} chat {CHAT} in the list", [("ACT", "m", "pin", [("pin", "закрепить", "pin"), ("unpin", "открепить", "unpin")]), CHAT]),
	B("chat_open", "chats", "stack", "открыть чат {CHAT}", "open chat {CHAT}", [CHAT]),
	B("chat_title", "chats", "rep", "название чата {CHAT}", "title of chat {CHAT}", [CHAT]),
	B("chat_find", "chats", "rep", "чат с названием {NAME}", "chat named {NAME}", [("NAME", "t", "", None)]),
	B("chat_unread", "chats", "rep", "непрочитанных в чате {CHAT}", "unread in chat {CHAT}", [CHAT]),
	B("chat_unread_total", "chats", "rep", "всего непрочитанных чатов", "unread chats total"),
	B("chat_muted", "chats", "bool", "чат {CHAT} без звука?", "chat {CHAT} is muted?", [CHAT]),
	B("chat_archived", "chats", "bool", "чат {CHAT} в архиве?", "chat {CHAT} is archived?", [CHAT]),

	# People
	B("usr_me", "users", "rep", "мой id (Избранное)", "my id (Saved Messages)"),
	B("usr_my_name", "users", "rep", "моё имя", "my name"),
	B("usr_name", "users", "rep", "имя {USER}", "name of {USER}", [("USER", "t", "", None)]),
	B("usr_username", "users", "rep", "username {USER}", "username of {USER}", [("USER", "t", "", None)]),
	B("usr_online", "users", "bool", "{USER} в сети?", "{USER} is online?", [("USER", "t", "", None)]),
	B("usr_contact", "users", "bool", "{USER} в контактах?", "{USER} is a contact?", [("USER", "t", "", None)]),
	B("usr_bot", "users", "bool", "{USER} — бот?", "{USER} is a bot?", [("USER", "t", "", None)]),
	B("usr_premium", "users", "bool", "у {USER} есть Premium?", "{USER} has Premium?", [("USER", "t", "", None)]),

	# Notifications
	B("ntf_toast", "notify", "stack", "показать подсказку {TEXT}", "show tooltip {TEXT}", [("TEXT", "t", "", None)]),
	B("ui_show", "notify", "stack", "показать окно {TEXT}", "show window {TEXT}", [("TEXT", "t", "", None)]),
	B("ui_ask", "notify", "stack", "спросить {TEXT}", "ask {TEXT}", [("TEXT", "t", "", None)]),
	B("ui_answer", "notify", "rep", "ответ", "answer"),
	B("ntf_notify", "notify", "stack", "показать уведомление {TITLE} с текстом {TEXT}", "show notification {TITLE} with text {TEXT}", [("TITLE", "t", "DarGram", None), ("TEXT", "t", "", None)], plat="a"),
	B("ntf_sound", "notify", "stack", "проиграть звук уведомления", "play notification sound"),
	B("ntf_vibrate", "notify", "stack", "вибрация {N} мс", "vibrate {N} ms", [("N", "n", "300", None)], plat="a"),
	B("ntf_log", "notify", "stack", "записать в журнал {TEXT}", "write to log {TEXT}", [("TEXT", "t", "", None)]),
	B("ntf_print", "notify", "stack", "вывести {TEXT} в терминал", "print {TEXT} to the terminal", [("TEXT", "t", "", None)], plat="d"),
	B("ntf_clear_log", "notify", "stack", "очистить журнал", "clear log"),

	# Time
	B("tm_now", "time", "rep", "сейчас {PART}", "current {PART}", [("PART", "m", "hour", [
		("year", "год", "year"), ("month", "месяц", "month"), ("day", "число", "day"), ("weekday", "день недели", "day of week"),
		("hour", "час", "hour"), ("minute", "минута", "minute"), ("second", "секунда", "second")])]),
	B("tm_unix", "time", "rep", "unix-время", "unix time"),
	B("tm_format", "time", "rep", "время {T} в виде {FMT}", "time {T} as {FMT}", [("T", "n", "", None), ("FMT", "t", "dd.MM.yyyy HH:mm", None)]),
	B("tm_timer", "time", "rep", "секунд с начала скрипта", "seconds since script start"),
	B("tm_days", "time", "rep", "дней до {D}.{MO}", "days until {D}.{MO}", [("D", "n", "1", None), ("MO", "n", "1", None)]),

	# System
	B("sys_setting", "system", "stack", "{ACT} настройку {S}", "{ACT} setting {S}", [("ACT", "m", "on", [("on", "включить", "enable"), ("off", "выключить", "disable")]), ("S", "m", "keep_deleted", YESNO_SETTINGS)]),
	B("sys_setting_get", "system", "bool", "настройка {S} включена?", "setting {S} is on?", [("S", "m", "keep_deleted", YESNO_SETTINGS)]),
	B("sys_value", "system", "stack", "настройке {S} задать значение {VALUE}", "set setting {S} to {VALUE}", [("S", "m", "font_size", VALUE_SETTINGS), ("VALUE", "t", "100", None)]),
	B("sys_value_get", "system", "rep", "значение настройки {S}", "value of setting {S}", [("S", "m", "font_size", VALUE_SETTINGS)]),
	B("sys_url", "system", "stack", "открыть ссылку {URL}", "open link {URL}", [("URL", "t", "https://", None)]),
	B("sys_copy", "system", "stack", "скопировать {TEXT}", "copy {TEXT}", [("TEXT", "t", "", None)]),
	B("sys_clipboard", "system", "rep", "текст из буфера обмена", "clipboard text"),
	B("sys_http", "system", "stack", "загрузить {URL} в {VAR}", "download {URL} into {VAR}", [("URL", "t", "https://", None), ("VAR", "v", "x", None)]),
	B("sys_http_post", "system", "stack", "отправить POST {BODY} как {TYPE} на {URL}, ответ в {VAR}", "POST {BODY} as {TYPE} to {URL}, reply into {VAR}", [("BODY", "t", "", None), ("TYPE", "m", "json", [("json", "JSON", "JSON"), ("form", "форму", "form"), ("text", "текст", "text")]), ("URL", "t", "https://", None), ("VAR", "v", "x", None)]),
	B("sys_platform", "system", "rep", "платформа", "platform"),
	B("sys_battery", "system", "rep", "заряд батареи", "battery level", plat="a"),
	B("sys_charging", "system", "bool", "заряжается?", "charging?", plat="a"),
	B("sys_connected", "system", "bool", "подключено к Telegram?", "connected to Telegram?"),
	B("sys_foreground", "system", "bool", "DarGram на экране?", "DarGram is on screen?"),
]

# What a script can do, shown before it is installed from a chat. The list comes from
# the blocks themselves, so the author can't hide anything.
# id, level (0 plain, 1 important, 2 dangerous), role, ru, en
# role: r reads chat data, c reads data from outside of chats, w sends data out
# {X} is the list of chats, sites or names taken from the blocks.
FACTS = [
	("send", 1, "w", "Отправляет сообщения от вашего имени: {X}", "Sends messages on your behalf: {X}"),
	("forward", 1, "rw", "Пересылает сообщения: {X}", "Forwards messages: {X}"),
	("net", 1, "w", "Обращается к сайтам: {X}", "Connects to websites: {X}"),
	("file", 1, "", "Отправляет файл, который вы сами укажете в редакторе", "Sends a file that you choose in the editor"),
	("delete_all", 2, "", "Удаляет сообщения у всех", "Deletes messages for everyone"),
	("delete_me", 1, "", "Удаляет сообщения у вас", "Deletes messages for you"),
	("edit", 1, "", "Изменяет ваши сообщения", "Edits your messages"),
	("react", 0, "", "Ставит реакции", "Adds reactions"),
	("pin", 1, "", "Закрепляет и открепляет сообщения", "Pins and unpins messages"),
	("read_mark", 0, "", "Отмечает чаты прочитанными: {X}", "Marks chats as read: {X}"),
	("chats", 1, "", "Меняет звук, архив и закрепление чатов: {X}", "Changes sound, archive and pinning of chats: {X}"),
	("open", 0, "", "Открывает чаты: {X}", "Opens chats: {X}"),
	("read_msg", 1, "r", "Видит сообщения, на которые срабатывает", "Sees the messages it reacts to"),
	("people", 0, "r", "Видит названия чатов, имена и статус людей", "Sees chat names, names and status of people"),
	("draft", 0, "r", "Читает текст в поле ввода", "Reads the text in the message field"),
	("clip_read", 2, "c", "Читает буфер обмена, там могут быть пароли", "Reads the clipboard, it may hold passwords"),
	("clip_write", 0, "", "Заменяет текст в буфере обмена", "Replaces the clipboard text"),
	("ask", 0, "r", "Задаёт вопросы в окне", "Asks questions in a window"),
	("show", 0, "", "Показывает окна, подсказки или уведомления", "Shows windows, tooltips or notifications"),
	("url", 1, "w", "Открывает ссылки: {X}", "Opens links: {X}"),
	("settings", 1, "", "Меняет настройки DarGram", "Changes DarGram settings"),
	("scripts", 1, "", "Управляет другими скриптами: {X}", "Controls your other scripts: {X}"),
]

# Facts of a block: (fact, input with the detail or "", input to check or "", its value)
def perms(b):
	id = b["id"]
	sends = lambda fact, detail="": [(fact, detail, "", "")]
	table = {
		"act_send_file": [("send", "CHAT", "", ""), ("net", "FILE", "", "")],
		"act_reply": sends("send", "@here"),
		"act_forward": sends("forward", "CHAT"),
		"act_edit": sends("edit"),
		"act_delete": [("delete_me", "", "MODE", "me"), ("delete_all", "", "MODE", "all")],
		"act_react": sends("react"),
		"act_pin": sends("pin"),
		"act_read": sends("read_mark", "CHAT"),
		"chat_open": sends("open", "CHAT"),
		"ev_message_text": sends("read_msg"),
		"ui_input_get": sends("draft"),
		"ui_ask": sends("ask"),
		"sys_clipboard": sends("clip_read"),
		"sys_copy": sends("clip_write"),
		"sys_url": sends("url", "URL"),
		"sys_http": sends("net", "URL"),
		"sys_http_post": sends("net", "URL"),
		"sys_setting": sends("settings"),
		"sys_value": sends("settings"),
		"ctl_script": sends("scripts", "NAME"),
		"ctl_signal": sends("scripts", "NAME"),
		"ctl_signal_value": sends("scripts", "NAME"),
		"ctl_stop": [("scripts", "@all", "WHAT", "all")],
	}
	if id in table:
		return table[id]
	if id in ("act_send", "act_send_silent", "act_schedule"):
		return sends("send", "CHAT")
	if id in ("ui_show", "ntf_toast", "ntf_notify"):
		return sends("show")
	if id == "msg_chat_title":
		return sends("people")
	if id.startswith("msg_") and id not in ("msg_chat", "msg_is_private", "msg_is_group", "msg_is_channel"):
		return sends("read_msg")
	if b["cat"] == "chats":
		return sends("chats", "CHAT") if b["shape"] == "stack" else sends("people")
	if b["cat"] == "users":
		return sends("people")
	return []

SHAPES = ["hat", "stack", "c", "c2", "cap", "ccap", "rep", "bool"]
TYPES = "tnbmvl"

def fact_index(id):
	return [f[0] for f in FACTS].index(id)

def check():
	ids = set()
	cats = {c[0] for c in CATS}
	import re
	for b in BLOCKS:
		assert b["id"] not in ids, b["id"]
		ids.add(b["id"])
		assert b["cat"] in cats, b["id"]
		assert b["shape"] in SHAPES
		names = [i[0] for i in b["inputs"]]
		for t in (b["ru"], b["en"]):
			found = re.findall(r"\{([A-Z0-9]+)\}", t)
			assert sorted(found) == sorted(names), (b["id"], found, names)
		for i in b["inputs"]:
			assert i[1] in TYPES
			if i[1] == "m":
				assert i[3] and i[2] in [k[0] for k in i[3]], b["id"]
		for fact, detail, cond, value in perms(b):
			assert ("{X}" in FACTS[fact_index(fact)][3]) == bool(detail), b["id"]
			assert detail[:1] in ("", "@") or detail in names, b["id"]
			assert not cond or cond in names, b["id"]

# Block text without its fields.
def plain(s):
	import re
	return " ".join(re.sub(r"\{[A-Z0-9]+\}", "", s).split())

def jstr(s):
	return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'

def java():
	out = []
	w = out.append
	w("package org.telegram.messenger.automation;")
	w("")
	w("// Generated by tools/blocks.py in the DarGram repository. Edit the generator, not this file.")
	w("public final class DarGramBlocks {")
	w("")
	w("\tpublic static final Category[] CATEGORIES = {")
	for c in CATS:
		w("\t\tnew Category(%s, 0x%08X, %s, %s)," % (jstr(c[0]), c[1], jstr(c[2]), jstr(c[3])))
	w("\t};")
	w("")
	w("\tpublic static final Def[] DEFS = {")
	for b in BLOCKS:
		if "a" not in b["plat"]:
			continue
		ci = [c[0] for c in CATS].index(b["cat"])
		ins = []
		for i in b["inputs"]:
			if i[1] == "m":
				keys = "new String[]{" + ", ".join(jstr(k[0]) for k in i[3]) + "}"
				ru = "new String[]{" + ", ".join(jstr(k[1]) for k in i[3]) + "}"
				en = "new String[]{" + ", ".join(jstr(k[2]) for k in i[3]) + "}"
				ins.append("new Input(%s, '%s', %s, %s, %s, %s)" % (jstr(i[0]), i[1], jstr(i[2]), keys, ru, en))
			else:
				ins.append("new Input(%s, '%s', %s, null, null, null)" % (jstr(i[0]), i[1], jstr(i[2])))
		inputs = "new Input[]{" + ", ".join(ins) + "}"
		facts = "".join(", new Perm(%d, %s, %s, %s)" % (fact_index(p[0]), jstr(p[1]), jstr(p[2]), jstr(p[3])) for p in perms(b))
		w("\t\tnew Def(%s, %d, Def.%s, %s, %s, %s, %s, %s%s)," % (jstr(b["id"]), ci, "SHAPE_" + b["shape"].upper(), jstr(b["ru"]), jstr(b["en"]), jstr(b["ru2"]), jstr(b["en2"]), inputs, facts))
	w("\t};")
	w("")
	w("\tpublic static final Fact[] FACTS = {")
	for f in FACTS:
		w("\t\tnew Fact(%s, %d, %s, %s, %s)," % (jstr(f[0]), f[1], jstr(f[2]), jstr(f[3]), jstr(f[4])))
	w("\t};")
	w("")
	w("\t// Blocks that work only in DarGram Desktop: id, Russian and English text.")
	w("\tpublic static final String[][] OTHER = {")
	for b in BLOCKS:
		if "a" not in b["plat"]:
			w("\t\t{%s, %s, %s}," % (jstr(b["id"]), jstr(plain(b["ru"])), jstr(plain(b["en"]))))
	w("\t};")
	w("")
	w("\tprivate DarGramBlocks() {")
	w("\t}")
	w("}")
	return "\n".join(out) + "\n"

def cstr(s):
	return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'

def cpp():
	out = []
	w = out.append
	w("/*")
	w("This file is part of DarGram, a modification of Telegram Desktop.")
	w("")
	w("For license and copyright information please follow this link:")
	w("https://github.com/telegramdesktop/tdesktop/blob/master/LEGAL")
	w("*/")
	w("// Generated by tools/blocks.py in the DarGram repository. Edit the generator, not this file.")
	w('#include "dargram/dargram_automation_blocks.h"')
	w("")
	w("namespace DarGram::Automation {")
	w("")
	w("const std::vector<Category> &Categories() {")
	w("\tstatic const auto result = std::vector<Category>{")
	for c in CATS:
		w("\t\t{ %s, 0x%08X, %s, %s }," % (cstr(c[0]), c[1], cstr(c[2]), cstr(c[3])))
	w("\t};")
	w("\treturn result;")
	w("}")
	w("")
	w("const std::vector<Def> &Defs() {")
	w("\tstatic const auto result = std::vector<Def>{")
	for b in BLOCKS:
		if "d" not in b["plat"]:
			continue
		ci = [c[0] for c in CATS].index(b["cat"])
		ins = []
		for i in b["inputs"]:
			opts = ""
			if i[1] == "m":
				opts = ", { " + ", ".join("{ %s, %s, %s }" % (cstr(k[0]), cstr(k[1]), cstr(k[2])) for k in i[3]) + " }"
			ins.append("{ %s, '%s', %s%s }" % (cstr(i[0]), i[1], cstr(i[2]), opts))
		facts = ", ".join("{ %d, %s, %s, %s }" % (fact_index(p[0]), cstr(p[1]), cstr(p[2]), cstr(p[3])) for p in perms(b))
		w("\t\t{ %s, %d, Shape::%s, %s, %s, %s, %s, { %s }, { %s } }," % (cstr(b["id"]), ci, b["shape"].capitalize(), cstr(b["ru"]), cstr(b["en"]), cstr(b["ru2"]), cstr(b["en2"]), ", ".join(ins), facts))
	w("\t};")
	w("\treturn result;")
	w("}")
	w("")
	w("const std::vector<Fact> &Facts() {")
	w("\tstatic const auto result = std::vector<Fact>{")
	for f in FACTS:
		w("\t\t{ %s, %d, %s, %s, %s }," % (cstr(f[0]), f[1], cstr(f[2]), cstr(f[3]), cstr(f[4])))
	w("\t};")
	w("\treturn result;")
	w("}")
	w("")
	w("// Blocks that work only in DarGram for Android.")
	w("const std::vector<Option> &OtherBlocks() {")
	w("\tstatic const auto result = std::vector<Option>{")
	for b in BLOCKS:
		if "d" not in b["plat"]:
			w("\t\t{ %s, %s, %s }," % (cstr(b["id"]), cstr(plain(b["ru"])), cstr(plain(b["en"]))))
	w("\t};")
	w("\treturn result;")
	w("}")
	w("")
	w("} // namespace DarGram::Automation")
	return "\n".join(out) + "\n"

if __name__ == "__main__":
	check()
	if len(sys.argv) > 1 and sys.argv[1] == "java":
		sys.stdout.write(java())
	elif len(sys.argv) > 1 and sys.argv[1] == "cpp":
		sys.stdout.write(cpp())
	else:
		print(len(BLOCKS), "blocks,", len(CATS), "categories")
