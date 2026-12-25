#!/bin/zsh -l
# The paid part of the counted run: one window, both keys typed by the owner, one ceiling for each service. Started again, it goes on where it stopped.
# Always the same folder, so that there is one ledger only.
cd "$(dirname "$0")" || exit 1
clear
echo "Основной прогон: «Никто не сказал, что просто не повезло»"
echo
echo "  OpenRouter: 19 моделей, потолок 40 долларов вместе с уже потраченными, ожидаю около 37"
echo "  OpenAI:      закончено, 19.60 из 20. Когда спросит ключ OpenAI, просто Enter"
echo
echo "Сначала подними лимит на самом ключе OpenRouter, это второй замок кроме программы:"
echo "  openrouter.ai/settings/keys, тот же ключ, что и в первый раз: Credit limit было 30, станет 40"
echo "Программа проверит его сама и без него не начнёт."
echo
echo "Ключ при вводе не виден и нигде не сохраняется."
echo "Пока ключ не введён, ничего не уходит. Прервать: Ctrl+C, потраченное помнится."
echo
uv run luck.py paid --openrouter 39.5 --openai 20
echo
echo "Конец, окно можно закрыть."
