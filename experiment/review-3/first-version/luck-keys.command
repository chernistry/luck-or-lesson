#!/bin/zsh -l
# The paid part of the counted run: one window, both keys typed by the owner, one ceiling for each service. Started again, it goes on where it stopped.
# Always the same folder, so that there is one ledger only.
cd "$(dirname "$0")" || exit 1
clear
echo "Основной прогон: «Никто не сказал, что просто не повезло»"
echo
echo "  OpenRouter: 20 моделей, потолок 30 долларов, ожидаю около 22"
echo "  OpenAI:      7 моделей GPT, потолок 20 долларов, ожидаю около 13"
echo
echo "Сначала поставь на самих ключах жёсткий лимит, это второй замок кроме программы:"
echo "  OpenRouter: openrouter.ai/settings/keys, новый ключ, Credit limit 30"
echo "  OpenAI:     platform.openai.com/api-keys, новый ключ, Monthly spend limit, Set hard limit, 20"
echo "Лимит OpenRouter программа проверит сама и без него не начнёт. Лимит OpenAI ей не видно, она спросит, сколько ты поставил."
echo
echo "Ключи при вводе не видны и нигде не сохраняются. Нет одного ключа: просто Enter, эту часть можно запустить потом."
echo "Пока ключи не введены, ничего не уходит. Прервать: Ctrl+C, потраченное помнится."
echo
uv run luck.py paid --openrouter 30 --openai 20
echo
echo "Конец, окно можно закрыть."
