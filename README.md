<a name="readme-top"></a>

[EN](README.md) | [JA](README_ja.md)

[![Contributors][contributors-shield]][contributors-url]
[![Forks][forks-shield]][forks-url]
[![Stargazers][stars-shield]][stars-url]
[![Issues][issues-shield]][issues-url]
[![License][license-shield]][license-url]

# ROS2 Web GUI Portal

A ROS 2 package that consolidates URLs published on ROS 2 topics into a single web portal page.


<!-- Table of Contents -->
<details>
  <summary>Table of Contents</summary>
  <ol>
    <li>
      <a href="#introduction">Introduction</a>
    </li>
    <li>
      <a href="#getting-started">Getting Started</a>
      <ul>
        <li><a href="#prerequisites">Prerequisites</a></li>
        <li><a href="#installation">Installation</a></li>
      </ul>
    </li>
    <li><a href="#launch-and-usage">Launch and Usage</a></li>
    <li><a href="#how-to-setup">How To Setup</a></li>
    <li><a href="#milestones">Milestones</a></li>
    <li><a href="#acknowledgments">Acknowledgments</a></li>
  </ol>
</details>




<!-- Repository overview -->
## Introduction

This repository provides a ROS 2 package that aggregates web GUI URLs published on ROS 2 topics (`std_msgs/msg/String`) and exposes them as buttons on a single portal page. Powered by FastAPI and Uvicorn in a background thread, it also publishes the portal URL and a generated QR code image (`sensor_msgs/msg/Image`) so users can easily open the portal from smartphones or other devices on the same network.


<p align="right">(<a href="#readme-top">back to top</a>)</p>



<!-- Getting Started -->
## Getting Started

This section describes how to set up this repository.


<p align="right">(<a href="#readme-top">back to top</a>)</p>

### Prerequisites

First, prepare the following environment before proceeding to the installation steps.

| System  | Version |
| ------------- | ------------- |
| ROS 2 | Rolling / Jazzy / Lyrical (ament_python) |
| Python | 3.x (`fastapi`, `uvicorn`, `pyyaml`, `qrcode[pil]`) |
| Browser / Tools | Chrome / Firefox / Chromium, `xdg-utils`, `rqt_image_view` |

<p align="right">(<a href="#readme-top">back to top</a>)</p>


### Installation
1. First, navigate to the `src` folder of your ROS 2 workspace.
    ```sh
    $ cd ~/colcon_ws/src
    ```
2. Clone the ROS package `ros2_web_gui_portal` into the `src` folder.
    ```sh
    $ git clone -b lyrical-devel https://github.com/OnoFumiya/ros2_web_gui_portal.git
    ```
3. Navigate into the cloned repository folder.
    ```sh
    $ cd ros2_web_gui_portal
    ```
4. Install the required dependencies.
    ```sh
    $ bash install.sh
    ```
5. Build the package.
    ```sh
    $ cd ~/colcon_ws/
    $ colcon build --symlink-install
    $ source ~/colcon_ws/install/setup.sh
    ```

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- Launch and Usage -->
## Launch and Usage
Once the package has been successfully built, you can verify its operation using the following steps:

1. In [gui_topics.yaml](config/gui_topics.yaml), update each GUI entry. \
    Here, we will proceed using the current default settings. \
    In addition, there are several arguments that can be set for [portal.launch.py](launch/portal.launch.py). \
    For detailed setup instructions, please refer to [this guide](#how-to-setup).

2. Starting the required URL publishers \
    Buttons for GUIs whose URL topic has not yet published a URL will be displayed as disabled (`(Not Ready)`) on the portal page. \
    If you set `wait_for_subscribers:=True`, the FastAPI server will wait until all configured GUI URLs have been received.

    For testing, you can publish sample URLs from the terminal as follows:
    ```sh
    $ ros2 topic pub /blockly_url_link std_msgs/msg/String '{data: "http://localhost:8000"}' --once
    ```
    ```sh
    $ ros2 topic pub /web_teleop_url_link std_msgs/msg/String '{data: "http://localhost:8001"}' --once
    ```

3. Once all the necessary changes are complete, you can launch [portal.launch.py](launch/portal.launch.py) to verify that it is working:
    ```sh
    $ ros2 launch ros2_web_gui_portal portal.launch.py
    ```

    You can open each registered Web GUI in a new tab from the portal page in your browser.

    You can also access the portal from a smartphone or another device on the same network by scanning the displayed QR code or opening `http://<IP>:<PORT>`.
> [!NOTE]
> The portal URL string and QR code image are each published once with `TRANSIENT_LOCAL` QoS to `portal_url_link` (`std_msgs/msg/String`) and `portal_url_qrcode` (`sensor_msgs/msg/Image`, `mono8`), respectively.

<p align="right">(<a href="#readme-top">back to top</a>)</p>


# How To Setup

This package allows you to **Register GUI Links**, **Configure Server & Browser Options**, and **Publish Portal Access Info (URL & QR Code)**.
Each entry in the YAML configuration maps a button label on the web portal to a ROS 2 `std_msgs/msg/String` topic publishing a URL.

The following section explains how to configure parameters using [`config/gui_topics.yaml`](config/gui_topics.yaml) and [`launch/portal.launch.py`](launch/portal.launch.py).

---

### 1. GUI Topics Configuration (`config/gui_topics.yaml`)

```yaml
guis:
  - gui_display_label: "Blockly Robot Control"
    url_topic_name: "/blockly_url_link"

  - gui_display_label: "Teleoperation Joystick"
    url_topic_name: "/web_teleop_url_link"
```

- **Key (`gui_display_label`):** Text displayed on the button in the portal UI.
- **Topic Name (`url_topic_name`):** ROS 2 topic name (`std_msgs/msg/String`) that publishes the target GUI URL.
- **Multiple Entries:** Add more items under `guis:` to display additional buttons vertically on the portal page.

---

### 2. Launch Arguments (`launch/portal.launch.py`)

| Argument | Default | Description |
| --- | --- | --- |
| `web_gui_namespace` | `""` | Namespace applied to the launched nodes |
| `browser_name` | `"ROS 2 Web GUI"` | Title displayed on the browser window and portal page |
| `url_links_config` | `config/gui_topics.yaml` | Path to the custom GUI topics YAML file |
| `port` | `9000` | Port number for the FastAPI web server |
| `wait_for_subscribers` | `False` | Wait until all configured URLs are received before starting the FastAPI server |
| `ui_bringup` | `True` | Automatically open the portal URL via `xdg-open` on launch |
| `qrcode_view` | `True` | Launch `rqt_image_view` to display the QR code topic |

Example with custom arguments:

```sh
$ ros2 launch ros2_web_gui_portal portal.launch.py port:=8080 browser_name:="Robot Portal" ui_bringup:=False qrcode_view:=False
```

---

### 3. Node Parameters (`portal_node`)

| Parameter | Type | Default | Description |
| --- | --- | --- | --- |
| `browser_name` | `string` | `"ROS 2 Web GUI"` | Portal page title |
| `web_portal_config_file` | `string` | `<pkg_share>/config/gui_topics.yaml` | Path to YAML configuration file |
| `web_portal_port` | `int` | `9000` | Web server port number |
| `ui_bringup` | `bool` | `False` | Open browser automatically via `xdg-open` |
| `wait_for_subscribers` | `bool` | `False` | Wait for all GUI URLs before starting the server |

> [!NOTE]
> **Host IP Detection**
> `network_address_manager.get_ipaddress()` determines the host IP address used for the portal URL (`http://<host>:<port>`) and QR code generation. Ensure network connectivity is available when running in default mode.

---

### 4. Web API Endpoints

The FastAPI server exposes the following endpoints:

- `GET /`: Serves the portal web page (`web/index.html`).
- `GET /api/guis`: Returns a JSON object mapping each GUI label to its current URL.
- `GET /api/config`: Returns a JSON object containing `title` and `guis`.


<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Milestones

- [ ] Support live / automatic UI refresh on the portal page when new URLs arrive.
- [ ] Support configurable IP address selection mode (e.g., interface or offline/local fallback).
- [ ] Add unit and integration tests for node parameters, API endpoints, and QR publishing.
- [ ] Finalize license metadata consistently across `package.xml` and `setup.py`.

Please check the [Issue page][issues-url] for current bugs and feature requests.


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