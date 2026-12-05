# GIF CPU Monitor

CPU使用率に応じてGIFの再生速度が変わる、右下常駐＆画面下部オーバーレイ表示に対応したCPUモニターアプリです。

## 主な機能

- **タスクトレイ常駐**: 起動時は邪魔にならないようにタスクトレイに常駐し、現在のトータルCPU使用率に応じてアイコンのGIFが回転します。
- **ボトムバー表示 (Show Bottom Bar)**: 画面の最下部にコア数に応じたGIFを並べて表示できます。`Total`, `Physical Core`, `Logical Core` のモードを切り替えることで、各コアのCPU使用率を個別にモニタリング可能です。（※表示されたGIFはマウスでドラッグして自由に移動できます）
- **カスタムGIF対応**: デフォルトのGIFからお好きなGIF画像に変更可能です。
- **解放モード (Release)**: 画面の四辺にGIFを敷き詰める特別なモードです。全体CPU使用率に連動して同期回転します。
- **設定の保存**: 選択したGIFやボトムバーの表示状態などの設定は保存され、次回起動時にも引き継がれます。

## 起動方法

### Pythonから実行する場合
```powershell
pip install -r requirements.txt
python main.py
```

### 実行ファイル(exe)から実行する場合
GitHubのリリースページ等からダウンロードした `gif_cpu_monitor.exe` をダブルクリックするだけで起動します。

## 使い方（システムトレイ）

タスクバー右下のシステムトレイにあるアイコンを**右クリック**すると、設定メニューが表示されます。

- **CPU Mode**: 
  - `Total`: 全体平均
  - `Physical`: 物理コア毎の平均
  - `Logical`: 論理コア単位
  - Physical / Logical では通知領域のアイコンもコア数分表示します。Windowsの設定によっては一部が「隠れているインジケーター」に入ります。各アイコンを右クリックして同じメニューを開けます。
- **Select Custom GIF...**: ローカルにある `.gif` ファイルを選択してアイコンやアニメーションを変更できます。
- **Set Speed Multiplier**: アニメーション速度の倍率を数値で設定します（0.1〜5.0）。
- **Set Sampling Rate (ms)**: CPUのサンプリング周期（ミリ秒）を設定します。
- **Toggle Stop Animation** / **Set Stop Threshold (%)**: CPU 使用率が閾値未満のときにアニメーションを停止する機能を有効化/閾値設定できます。
- **解放 (Release)**: 画面の四辺にGIFを並べる解放モードを切り替えます。
- **Show/Hide Bottom Bar**: 画面下部にコア数分のGIFを並べて表示するかどうかを切り替えます。
- **Exit**: プログラムを終了します。

---

## 開発者向け: ビルドと配布方法 (GitHub Releases)

このアプリを1つの実行ファイル（`.exe`）にまとめて、GitHubで他の人に配布する手順です。

### 1. 実行ファイルのビルド

あらかじめ `PyInstaller` がインストールされている環境で、同梱のスクリプトを使ってビルドします。

```powershell
# 仮想環境がある場合は先に有効化してください
.\.venv\Scripts\Activate.ps1    
python -m pip install -r requirements.txt pyinstaller

# ビルドスクリプトを実行
.\build_exe.ps1
```

ビルドが完了すると、`dist/cpu_monitor_animation.exe`、`dist/cpu_monitor_ultrafast_utada.exe`、`dist/cpu_monitor_happycat.exe`、`dist/cpu_monitor_utada.exe` が作成されます。それぞれ名前のGIFを初期状態で内蔵し、単体で実行できます。設定は各exeで別々に保存されます。

### 2. GitHub Releases での配布

1. ご自身の GitHub リポジトリのページを開きます。
2. 右側にある **「Releases」** の項目から **「Create a new release」** をクリックします。
3. **Choose a tag** で適当なバージョン名（例: `v1.0.0`）を入力し、Create new tag を選びます。
4. **Release title** にタイトル（例: `Initial Release`）を入力し、**Describe this release** にアプリの説明や使い方を書きます（このREADMEの内容をコピーしても構いません）。
5. `dist/cpu_monitor_ultrafast_utada.exe` と `dist/cpu_monitor_happycat.exe` をZIPファイルに圧縮し、「Attach binaries by dropping them here or selecting them.」のエリアにドラッグ＆ドロップしてアップロードします。各GIFを利用者に配布できる権利も確認してください。
6. **「Publish release」** ボタンを押せば公開完了です！

これ以降、他の人は好きなバージョンをダウンロードして実行できます。
