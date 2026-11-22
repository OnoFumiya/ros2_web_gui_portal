<a name="readme-top"></a>

[EN](README.md) | [JA](README_ja.md)

[![Contributors][contributors-shield]][contributors-url]
[![Forks][forks-shield]][forks-url]
[![Stargazers][stars-shield]][stars-url]
[![Issues][issues-shield]][issues-url]
[![License][license-shield]][license-url]

# ROS2 Web GUI Portal

ROS 2 のトピック上で配信されている URL を単一の Web ポータルページに集約する ROS 2 パッケージです。


<!-- Table of Contents -->
<details>
  <summary>Table of Contents</summary>
  <ol>
    <li>
      <a href="#概要">概要</a>
    </li>
    <li>
      <a href="#セットアップ方法">セットアップ方法</a>
      <ul>
        <li><a href="#前提条件">前提条件</a></li>
        <li><a href="#インストール方法">インストール方法</a></li>
      </ul>
    </li>
    <li><a href="#使用方法">使用方法</a></li>
    <li><a href="#パラメータ設定">パラメータ設定</a></li>
    <li><a href="#milestones">Milestones</a></li>
    <li><a href="#acknowledgments">Acknowledgments</a></li>
  </ol>
</details>




<!-- Repository overview -->
## 概要

本リポジトリは、ROS 2 のトピック（`std_msgs/msg/String`）上に配信される各種 Web GUI の URL を集約し、単一のポータルページ上のボタンとして公開する ROS 2 パッケージを提供します。バックグラウンドスレッドで FastAPI と Uvicorn を動作させるほか、ポータル URL および生成した QR コード画像（`sensor_msgs/msg/Image`）をトピック配信するため、同一ネットワーク上のスマートフォンや別端末からも簡単にアクセスできます。


<p align="right">(<a href="#readme-top">back to top</a>)</p>



<!-- Getting Started -->
## セットアップ方法

本セクションでは、本リポジトリのセットアップ手順を説明します。


<p align="right">(<a href="#readme-top">back to top</a>)</p>

### 前提条件

インストール手順に進む前に、以下の環境を準備してください。

| System  | Version |
| ------------- | ------------- |
| ROS 2 | Rolling / Jazzy / Lyrical (ament_python) |
| Python | 3.x (`fastapi`, `uvicorn`, `pyyaml`, `qrcode[pil]`) |
| Browser / Tools | Chrome / Firefox / Chromium, `xdg-utils`, `rqt_image_view` |

<p align="right">(<a href="#readme-top">back to top</a>)</p>


### インストール方法
1. まず、ROS 2 ワークスペースの `src` フォルダに移動します。
    ```sh
    $ cd ~/colcon_ws/src
    ```
2. ROS パッケージ `ros2_web_gui_portal` を `src` フォルダにクローンします。
    ```sh
    $ git clone -b lyrical-devel https://github.com/OnoFumiya/ros2_web_gui_portal.git
    ```
3. クローンしたリポジトリフォルダに移動します。
    ```sh
    $ cd ros2_web_gui_portal
    ```
4. 必要な依存関係をインストールします。
    ```sh
    $ bash install.sh
    ```
5. パッケージをビルドします。
    ```sh
    $ cd ~/colcon_ws/
    $ colcon build --symlink-install
    $ source ~/colcon_ws/install/setup.sh
    ```

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- Launch and Usage -->
## 使用方法
パッケージのビルドが完了したら、以下の手順で動作を確認できます。

1. [gui_topics.yaml](config/gui_topics.yaml) で各 GUI 設定を更新します。 \
    ここでは現在のデフォルト設定のまま進めます。 \
    また、[portal.launch.py](launch/portal.launch.py) には設定可能な引数がいくつか用意されています。 \
    詳細な設定手順については [こちらのガイド](#how-to-setup) を参照してください。

2. 必要な URL 配信元の起動 \
    URL トピックからまだ URL が配信されていない GUI のボタンは、ポータル画面上で無効化（`(Not Ready)`）された状態で表示されます。 \
    `wait_for_subscribers:=True` を指定すると、設定された全 GUI の URL を受信するまで FastAPI サーバーの起動を待機します。

    動作確認用に、ターミナルからサンプル URL を配信するコマンドは以下の通りです。
    ```sh
    $ ros2 topic pub /blockly_url_link std_msgs/msg/String '{data: "http://localhost:8000"}' --once
    ```
    ```sh
    $ ros2 topic pub /web_teleop_url_link std_msgs/msg/String '{data: "http://localhost:8001"}' --once
    ```

3. 必要な変更が完了したら、[portal.launch.py](launch/portal.launch.py) を起動して動作確認を行います。
    ```sh
    $ ros2 launch ros2_web_gui_portal portal.launch.py
    ```

    ブラウザのポータル画面から、登録された各 Web GUI を新しいタブで開くことができます。

    同一ネットワークに接続されたスマートフォンや別端末から、表示された QR コードを読み取るか `http://<IP>:<PORT>` にアクセスすることでもポータルを操作できます。
> [!NOTE]
> ポータル URL 文字列と QR コード画像は、それぞれ `TRANSIENT_LOCAL` QoS で `portal_url_link`（`std_msgs/msg/String`）および `portal_url_qrcode`（`sensor_msgs/msg/Image`, `mono8`）トピックに配信されます。

<p align="right">(<a href="#readme-top">back to top</a>)</p>


# パラメータ設定

本パッケージでは、**GUI リンクの登録**、**サーバー・ブラウザオプションの設定**、および **ポータルアクセス情報（URL・QR コード）の配信** を行えます。
YAML 設定の各エントリは、Web ポータル上のボタンラベルと URL を配信する ROS 2 `std_msgs/msg/String` トピックを紐づけます。

以下のセクションでは、[`config/gui_topics.yaml`](config/gui_topics.yaml) と [`launch/portal.launch.py`](launch/portal.launch.py) を例にパラメータ設定方法を説明します。

---

### 1. GUI トピック設定 (`config/gui_topics.yaml`)

```yaml
guis:
  - gui_display_label: "Blockly Robot Control"
    url_topic_name: "/blockly_url_link"

  - gui_display_label: "Teleoperation Joystick"
    url_topic_name: "/web_teleop_url_link"
```

- **キー (`gui_display_label`):** ポータル UI のボタンに表示されるテキスト。
- **トピック名 (`url_topic_name`):** 対象 GUI の URL を配信する ROS 2 トピック名（`std_msgs/msg/String`）。
- **複数エントリ:** `guis:` 以下に項目を追加すると、ポータル画面上にボタンが縦並びで追加されます。

---

### 2. Launch 引数 (`launch/portal.launch.py`)

| 引数 | デフォルト値 | 説明 |
| --- | --- | --- |
| `web_gui_namespace` | `""` | 起動するノードに適用する名前空間 |
| `browser_name` | `"ROS 2 Web GUI"` | ブラウザウィンドウおよびポータルページに表示するタイトル |
| `url_links_config` | `config/gui_topics.yaml` | カスタム GUI トピック YAML ファイルのパス |
| `port` | `9000` | FastAPI Web サーバーのポート番号 |
| `wait_for_subscribers` | `False` | FastAPI サーバーを起動する前に全 URL の受信を待機するかどうか |
| `ui_bringup` | `True` | 起動時に `xdg-open` でポータル URL を自動的に開くかどうか |
| `qrcode_view` | `True` | QR コードトピックを表示するために `rqt_image_view` を起動するかどうか |

カスタム引数を指定した起動例:

```sh
$ ros2 launch ros2_web_gui_portal portal.launch.py port:=8080 browser_name:="Robot Portal" ui_bringup:=False qrcode_view:=False
```

---

### 3. ノードパラメータ (`portal_node`)

| パラメータ | 型 | デフォルト値 | 説明 |
| --- | --- | --- | --- |
| `browser_name` | `string` | `"ROS 2 Web GUI"` | ポータルページのタイトル |
| `web_portal_config_file` | `string` | `<pkg_share>/config/gui_topics.yaml` | YAML 設定ファイルのパス |
| `web_portal_port` | `int` | `9000` | Web サーバーのポート番号 |
| `ui_bringup` | `bool` | `False` | `xdg-open` でブラウザを自動的に開くかどうか |
| `wait_for_subscribers` | `bool` | `False` | サーバー起動前に全 GUI URL を待機するかどうか |

> [!NOTE]
> **ホスト IP アドレスの検出**
> `network_address_manager.get_ipaddress()` は、ポータル URL（`http://<host>:<port>`）および QR コード生成に使用するホスト IP アドレスを取得します。デフォルトモードで実行する際はネットワーク接続が利用可能であることを確認してください。

---

### 4. Web API エンドポイント

FastAPI サーバーは以下のエンドポイントを公開します:

- `GET /`: ポータル Web ページ（`web/index.html`）を返します。
- `GET /api/guis`: 各 GUI ラベルと現在の URL を対応づけた JSON オブジェクトを返します。
- `GET /api/config`: `title` と `guis` を含む JSON オブジェクトを返します。


<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Milestones

- [ ] 新しい URL 受信時にポータルページ上で自動/ライブ更新できるよう対応する。
- [ ] IP アドレス選択モード（インターフェース指定やオフライン/ローカルフォールバック等）を設定可能にする。
- [ ] ノードパラメータ、API エンドポイント、QR 配信の単体テスト・結合テストを追加する。
- [ ] `package.xml` と `setup.py` 間でライセンス表記を統一する。

現在のバグや機能要望については [Issue ページ][issues-url] をご確認ください。


## Acknowledgments
- [FastAPI](https://fastapi.tiangolo.com/)
- [Uvicorn](https://www.uvicorn.org/)
- [ROS 2](https://docs.ros.org/)

<p align="right">(<a href="#readme-top">back to top</a>)</p>

[contributors-shield]: https://img.shields.io/github/contributors/OnoFumiya/ros2_web_gui_portal.svg?style=for-the-badge
[contributors-url]: https://github.com/OnoFumiya/ros2_web_gui_portal/graphs/contributors
[forks-shield]: https://img.shields.io/github/forks/OnoFumiya/ros2_web_gui_portal.svg?style=for-the-badge
[forks-url]: https://github.com/OnoFumiya/ros2_web_gui_portal/network/members
[stars-shield]: https://img.shields.io/github/stars/OnoFumiya/ros2_web_gui_portal.svg?style=for-the-badge
[stars-url]: https://github.com/OnoFumiya/ros2_web_gui_portal/stargazers
[issues-shield]: https://img.shields.io/github/issues/OnoFumiya/ros2_web_gui_portal.svg?style=for-the-badge
[issues-url]: https://github.com/OnoFumiya/ros2_web_gui_portal/issues
[license-shield]: https://img.shields.io/github/license/OnoFumiya/ros2_web_gui_portal.svg?style=for-the-badge
[license-url]: LICENSE