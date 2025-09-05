#Import all need libs\modules
import telebot
import os
import requests
import pip
from dotenv import load_dotenv
from telebot.handler_backends import State
from telebot.handler_backends import StatesGroup
from telebot.storage import StateMemoryStorage
from telebot import custom_filters
from keep_alive import keep_alive
from requests.exceptions import ConnectionError,ConnectTimeout

pip.main(["install","python-dotenv","pyTelegramBotAPI"])

#Token of bot.
load_dotenv()
token = os.getenv("BOT_TOKEN")

bot = telebot.TeleBot(token,state_storage=StateMemoryStorage())

bot.add_custom_filter(custom_filters.StateFilter(bot=bot))

#States
class ConvertSteps(StatesGroup):
    from_ = State()
    to_ = State()
    amount_ = State()
    conv_ = State()

params = {}

headers = {
    "User-Agent":
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:142.0) Gecko/20100101 Firefox/142.0"
}

#Start bot
@bot.message_handler(commands=["start"])
def start(startmsg):
    bot.send_message(startmsg.chat.id,
        f"""
        Hello,{startmsg.from_user.first_name} !
        Welcome to the MoneyConverterBot!
        This bot can converting your money.
        Enter the "/help" or just press on this -> /help.
        """)

#list the all currency:
list_currencies = [
    "USD","EUR","JPY",
    "GBP","CAD","AUD",
    "CHF","CNY","SGD",
    "NOK","UAH","RUB","PLN"
]

@bot.message_handler(commands=["showlistsupp"])
def list_supp(supp):
    bot.send_message(supp.chat.id,f"{list_currencies}")

#Helper
@bot.message_handler(commands=["help"])
def helper(help):
    bot.send_message(help.chat.id,
        """Hello, i'm your personaly helper !
        This is a list all command  wchich this bot can support:
        /start - start your bot and greeting with you.
        /help - your navigate helper.
        /showlistsupp - show the list, all access currencies wchich this bot supported.
        /start2_ - launch of the converting.
        This bot use API.
        For more info for this API just enter or press this command:
        /moreinfoAPI
        Please folow this instruction if you want to get result of converting:
        For example:
        1.From: USD or usd
        2.To: EUR  or eur
        3.Amount: 100,2.5,6.7...
        4.At the last you need to write 'conv' or 'convert', but only after than you write first,second and 3-th values
        If you need to restart bot, just press on this --> /start.
        """)

@bot.message_handler(commands=["moreinfoAPI"])
def moreinfoAPI(links):
    bot.send_message(links.chat.id,
        """
        The all need docs for API:
        For this API:
        1.Dcumentation API: https://www.exchangerate-api.com/docs/free
        2.Main site API: https://www.exchangerate-api.com/
        3.Terms for API: https://www.exchangerate-api.com/terms
        """)

@bot.message_handler(commands=["start2_"])
def start2(s):
    bot.set_state(s.from_user.id,ConvertSteps.from_,s.chat.id)
    bot.send_message(s.chat.id,"Success")

#Converting your currency.
#From
@bot.message_handler(state=ConvertSteps.from_)
def From(fr):
    if fr.text.upper().strip() in list_currencies:
        try:
            bot.set_state(fr.from_user.id,ConvertSteps.to_,fr.chat.id)
        
            bot.send_message(fr.chat.id,f"Success! From: {fr.text.upper().strip()}")
        
            params["base"] = fr.text.upper().strip()
        
        except ValueError:
            bot.send_message(fr.chat.id,"Wrong data type, must be string!")
    else:
        bot.send_message(fr.chat.id,
        f"""
        Please choose the one of the accessed currencies.
        Check list of all access currency: /showlistsupp
        """)

#In curr
@bot.message_handler(state=ConvertSteps.to_)
def Where(To_):
    if To_.text.upper().strip() in list_currencies:
        try:
            bot.set_state(To_.from_user.id,ConvertSteps.amount_,To_.chat.id)
        
            bot.send_message(To_.chat.id,f"Success! To: {To_.text.strip().upper()}")
        
            params["target_code"] = To_.text.upper().strip()
        except ValueError:
            bot.send_message(To_.chat.id,"Wrong data type, must be string!")
    else:
        bot.send_message(To_.chat.id,
        f"""
        Please choose the one of the accessed currencies.
        Check list of all access currencies: /showlistsupp
        """)


#Count
@bot.message_handler(state=ConvertSteps.amount_)
def amount(am):
    try:
        value = float(am.text.strip())
        params["amount"] = value
        bot.set_state(am.from_user.id, ConvertSteps.conv_, am.chat.id)
        bot.send_message(am.chat.id, "Success!")
    except ValueError:
        bot.send_message(am.chat.id, "Please write only digits. Example: 2.5 or 25 or check /help")


@bot.message_handler(state=ConvertSteps.conv_)
def convert(conv):
    if conv.text.lower() in ["convert","conv"]:
        try:
            bot.delete_state(conv.from_user.id,conv.chat.id)
            try:
                response = requests.get(url="https://api.exchangerate-api.com/v4/latest/USD",headers=headers,params=params,timeout=59)
            except (ConnectTimeout,ConnectionError):
                bot.send_message(conv.chat.id,"Error connection on server API.")
                
            result = response.json()["rates"][params["target_code"]]
            
            converted = float(params["amount"]) * result
            
            bot.send_message(conv.chat.id,
                f"""
                Response:
                Result of converting: 
                From: {params["base"]}
                To: {params["target_code"]}
                Amount: {params["amount"]}
                Total: {params["amount"]} {params["base"]} = {converted} {params["target_code"]}""")
        except ValueError:
            bot.send_message(conv.chat.id,"Wrong data type.")
        except KeyError:
            bot.send_message(conv.chat.id,"Wrong key..")
    else: 
        bot.send_message(conv.chat.id,"Please, just enter the 'convert' or 'conv' ")

keep_alive()

bot.polling(non_stop=True)
