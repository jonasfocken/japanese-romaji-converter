from japanese_romaji_converter.romanize_jp import romanize_batch

if __name__ == '__main__':
    TESTS = [
        "田中さん、こんにちは。", "今日はいい天気ですね。", "学校へ行きます。",
        "健くん、待って!", "お母さんは台所にいます。", "東京タワーを見ましたか?",
        "山田先生、質問があります。", "新聞を読みました。", "慎也さんに会いました。",
        "大阪に住んでいます。", "おばあさんとお姉さんが来ました。", "「元気?」と聞きました。",
        "コーヒーとケーキを買いました。", "学校の前で会いましょう。", "お兄さんはどこにいますか?",
        "新しい先生が来ました。", "小さいですね。", "兄さん、ちょっと待ってください。",
        "面白いですね、この映画。",
        "工藤新一", "毛利蘭", "田中殿へ。", "鈴木殿、お願いします。", "田中様、お世話になります。",
        "鈴木様、こちらへ。", "あなた方の実りのない捜査に—", "フンッ ガキの推理だな", "なっ…",
        "（主人）ああっ", "ヨーコちゃ〜ん",
    ]
    EXPECTED = [
        'tanaka-san, konnichiwa.', 'kyō wa ii tenki desu ne.', 'gakkō e ikimasu.',
        'ken-kun, matte!', 'okā-san wa daidokoro ni imasu.', 'tōkyōtawā o mimashita ka?',
        'yamada-sensei, shitsumon ga arimasu.', 'shinbun o yomimashita.', "shin'ya-san ni aimashita.",
        'ōsaka ni sunde imasu.', 'obā-san to onē-san ga kimashita.', '"genki?" to kikimashita.',
        'kōhī to kēki o kaimashita.', 'gakkō no mae de aimashō.', 'onii-san wa doko ni imasu ka?',
        'atarashii sensei ga kimashita.', 'chiisai desu ne.', 'nii-san, chotto matte kudasai.',
        'omoshiroi desu ne, kono eiga.',
        "kudō shin'ichi", "mōri ran", "tanaka-dono e.", "suzuki-dono, onegai shimasu.",
        "tanaka-sama, osewa ni narimasu.", "suzuki-sama, kochira e.", "anata kata no minori no nai sōsa ni—",
        "fun' gaki no suiri da na", "na'...", "(shujin) ā'", "yōko-chān",
    ]
    results = romanize_batch(TESTS)
    correct = 0
    for i, (got, exp) in enumerate(zip(results, EXPECTED), 1):
        ok = got == exp
        correct += ok
        mark = 'OK  ' if ok else 'FAIL'
        print(f'{mark} {i:2d}: {got}')
        if not ok:
            print(f'      expected: {exp}')
    print(f'\n{correct}/{len(TESTS)} correct')
