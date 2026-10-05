import os

from ament_index_python.packages import get_package_share_directory

import uvicorn

from fastapi import FastAPI
from fastapi.responses import FileResponse


class FastAPIProtocol:

    def __init__(self):
        pass

    def create_fastapi_app(self, gui_urls, portal_title):

        pkg_share = get_package_share_directory(
            'ros2_web_gui_portal'
        )

        app = FastAPI(
            title=portal_title
        )

        web_dir = os.path.abspath(
            os.path.join(pkg_share, 'web')
        )

        css_file = os.path.join(
            web_dir,
            'css',
            'style.css'
        )

        js_file = os.path.join(
            web_dir,
            'js',
            'gui.js'
        )

        index_file = os.path.join(
            web_dir,
            'index.html'
        )

        @app.get('/')
        async def index():

            return FileResponse(index_file)

        @app.get('/css/style.css')
        async def style_css():

            return FileResponse(
                css_file,
                media_type='text/css'
            )

        @app.get('/js/gui.js')
        async def gui_js():

            return FileResponse(
                js_file,
                media_type='application/javascript'
            )

        @app.get('/api/guis')
        async def get_guis():

            return gui_urls

        @app.get('/api/config')
        async def get_config():

            return {
                'title': portal_title,
                'guis': gui_urls
            }

        return app

    def run_web_server(self, app, host, port):

        uvicorn.run(
            app,
            host=host,
            port=port,
            log_level='info'
        )