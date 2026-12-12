(() => {
  "use strict";
  // Everything a creator reads is here, once per language the editor has.
  const STRINGS = {
    "zh-CN": {
      empty: "时间线上还没有片段", loadFailed: "暂时读不到时间线", moveFailed: "这次没有移动成功",
      untitled: "未命名片段", startsAt: "从 {seconds} 秒开始", earlier: "提前 1 秒", later: "推后 1 秒",
    },
    "zh-TW": {
      empty: "時間軸上還沒有片段", loadFailed: "暫時讀不到時間軸", moveFailed: "這次沒有移動成功",
      untitled: "未命名片段", startsAt: "從 {seconds} 秒開始", earlier: "提前 1 秒", later: "延後 1 秒",
    },
    en: {
      empty: "No clips on the timeline yet", loadFailed: "The timeline can't be read right now", moveFailed: "That move did not go through",
      untitled: "Untitled clip", startsAt: "Starts at {seconds} s", earlier: "One second earlier", later: "One second later",
    },
    es: {
      empty: "Aún no hay clips en la línea de tiempo", loadFailed: "Ahora mismo no se puede leer la línea de tiempo", moveFailed: "Ese movimiento no se aplicó",
      untitled: "Clip sin título", startsAt: "Empieza en {seconds} s", earlier: "Un segundo antes", later: "Un segundo después",
    },
    fr: {
      empty: "Aucun clip sur la timeline pour l'instant", loadFailed: "La timeline est illisible pour le moment", moveFailed: "Ce déplacement n'a pas abouti",
      untitled: "Clip sans titre", startsAt: "Commence à {seconds} s", earlier: "Une seconde plus tôt", later: "Une seconde plus tard",
    },
    de: {
      empty: "Noch keine Clips in der Timeline", loadFailed: "Die Timeline kann gerade nicht gelesen werden", moveFailed: "Diese Verschiebung hat nicht geklappt",
      untitled: "Unbenannter Clip", startsAt: "Beginnt bei {seconds} s", earlier: "Eine Sekunde früher", later: "Eine Sekunde später",
    },
    ja: {
      empty: "タイムラインにまだクリップがありません", loadFailed: "いまはタイムラインを読み込めません", moveFailed: "今回は移動できませんでした",
      untitled: "無題のクリップ", startsAt: "{seconds} 秒から開始", earlier: "1 秒前へ", later: "1 秒後へ",
    },
    ko: {
      empty: "타임라인에 아직 클립이 없습니다", loadFailed: "지금은 타임라인을 읽을 수 없습니다", moveFailed: "이번에는 이동하지 못했습니다",
      untitled: "제목 없는 클립", startsAt: "{seconds}초에서 시작", earlier: "1초 앞으로", later: "1초 뒤로",
    },
    pt: {
      empty: "Ainda não há clipes na linha do tempo", loadFailed: "Não é possível ler a linha do tempo agora", moveFailed: "Esse movimento não foi aplicado",
      untitled: "Clipe sem título", startsAt: "Começa em {seconds} s", earlier: "Um segundo antes", later: "Um segundo depois",
    },
    ar: {
      empty: "لا توجد مقاطع على الخط الزمني بعد", loadFailed: "تتعذّر قراءة الخط الزمني الآن", moveFailed: "لم تُنفَّذ هذه الحركة",
      untitled: "مقطع بلا عنوان", startsAt: "يبدأ عند {seconds} ث", earlier: "قبل بثانية واحدة", later: "بعد بثانية واحدة",
    },
  };
  const list = document.querySelector("[data-list]");
  const note = document.querySelector("[data-note]");
  let locale = "en", generation = 0;

  function t(key, values = {}) {
    let text = (STRINGS[locale] || STRINGS.en)[key] ?? STRINGS.en[key];
    for (const [name, value] of Object.entries(values)) text = text.replace(`{${name}}`, String(value));
    return text;
  }

  function node(tag, className, text) {
    const element = document.createElement(tag);
    if (className) element.className = className;
    if (text !== undefined) element.textContent = text;
    return element;
  }

  function say(key) {
    note.textContent = key ? t(key) : "";
    note.hidden = !key;
  }

  function button(label, sign, disabled, act) {
    const element = node("button", "nudge-button", sign);
    element.type = "button";
    element.title = label;
    element.setAttribute("aria-label", label);
    element.disabled = disabled;
    element.addEventListener("click", act);
    return element;
  }

  // One bridge call: timeline.edit, a move, on the revision this Panel read.
  // The Host refuses anything the manifest's editable boundary does not cover.
  async function move(clip, revision, by) {
    try {
      await lumeri.call("timeline.edit", {
        op: "move_clip", clip_id: clip.id, track_id: clip.track_id,
        start: Math.max(0, Math.round((Number(clip.start) + by) * 1000) / 1000), revision,
      });
    } catch {
      await draw();
      say("moveFailed");
      return;
    }
    await draw();
  }

  async function draw() {
    const mine = ++generation;
    let view;
    try {
      view = await lumeri.call("project.view", { view: "timeline" });
    } catch {
      if (mine !== generation) return;
      list.replaceChildren();
      say("loadFailed");
      return;
    }
    if (mine !== generation) return;
    const clips = (Array.isArray(view?.data?.clips) ? view.data.clips : [])
      .filter((clip) => clip && typeof clip.id === "string" && Number.isFinite(Number(clip.start)));
    say(clips.length ? "" : "empty");
    list.replaceChildren(...clips.map((clip) => {
      const row = node("div", "nudge-row");
      const main = node("div", "nudge-main");
      main.append(
        node("span", "nudge-name", String(clip.name || "").trim() || t("untitled")),
        node("span", "nudge-time", t("startsAt", { seconds: Number(clip.start).toFixed(1) })),
      );
      row.append(
        main,
        button(t("earlier"), "−1", Number(clip.start) <= 0, () => move(clip, view.revision, -1)),
        button(t("later"), "+1", false, () => move(clip, view.revision, 1)),
      );
      return row;
    }));
  }

  lumeri.ready().then((info) => { locale = info.locale; draw(); });
  lumeri.on("project.changed", () => { draw(); });
  lumeri.on("locale.changed", (data) => { locale = String(data?.locale || locale); draw(); });
})();
