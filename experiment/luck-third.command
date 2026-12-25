#!/bin/zsh -l
# GPT's missing part of the counted run: one window, one key typed by the owner, one ceiling. Started again, it goes on where it stopped.
# Always the same folder, so that there is one ledger only.
cd "$(dirname "$0")" || exit 1
clear
echo "Недостающая часть GPT, за счёт гранта OpenAI"
echo
echo "  Ожидаю от 15 до 21 доллара. Программа сама остановится на 49,40."
echo
echo "  1. На platform.openai.com в проекте luck-research подними месячный лимит с 20 до 70 долларов"
echo "     (Settings, Limits). Это второй замок, кроме программы. Без этого OpenAI откажет почти сразу."
echo "  2. В том же проекте создай новый ключ: API keys, Create new secret key, права All."
echo "  3. Скопируй ключ, вставь его сюда (Cmd+V) и нажми Enter. На экране ничего не появится, так и должно быть."
echo
echo "Ключ нигде не сохраняется. Пока он не введён, ничего не уходит. Прервать: Ctrl+C, потраченное помнится."
echo
uv run luck_third.py run
luck_rc=$?
echo
case "$luck_rc" in
  0) echo "Готово, окно можно закрыть. Ключ на странице OpenAI можно удалить." ;;
  3) echo "Всё для главных вопросов собрано. Не хватает только побочной части. Напиши Claude в чат, что здесь стоит." ;;
  *) echo "Остановилось раньше конца. Принятые ответы и записанные оценки используются снова, прерванные запросы, возможно, придётся оплатить ещё раз. Напиши Claude в чат, что здесь стоит." ;;
esac
exit "$luck_rc"
