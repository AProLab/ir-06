import streamlit as st
import requests
import base64


class PlantIdentifier:
    """식물 인식 클래스"""

    def __init__(self, api_key: str, model: str = "gpt-5"):
        self.api_key = api_key
        self.model = model
        self.api_url = "https://api.openai.com/v1/chat/completions"

    def _encode_image(self, file_image) -> str:
        """이미지를 Base64로 인코딩"""
        file_image.seek(0)
        image_bytes = file_image.read()
        return base64.b64encode(image_bytes).decode("utf-8")

    def _build_prompt(self, base64_image: str) -> list:
        """이미지 인식용 프롬프트 생성"""
        return [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": """
                            입력된 사진 속 식물을 인식하고, [출력 예1] 형식과 같이 출력해 주세요

                            [출력 예 1]
                            **:red[[식물명]]**: [인식된 식물이름]\n\n
                            **:blue[[키우는 방법]]**: [식물 키우는 방법 요약]

                            입력된 사진으로 식물을 인식할 수 없거나, 관련 없는 사진일 경우 [출력 예 2]와 같이 출력하세요

                            [출력 예 2]
                            **죄송합니다. 인식할 수 없는 사진입니다.**
                        """
                    },
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}
                    }
                ]
            }
        ]

    def recognize(self, file_image) -> str:
        """식물 인식 요청 실행"""
        base64_image = self._encode_image(file_image)
        messages = self._build_prompt(base64_image)

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }

        payload = {
            "model": self.model,
            "messages": messages
        }

        response = requests.post(self.api_url, headers=headers, json=payload)
        response.raise_for_status()

        return response.json()['choices'][0]['message']['content']


class PlantApp:
    """Streamlit 기반 식물 인식 앱"""

    def __init__(self):
        self.api_key = None
        self.file_image_plant = None
        self.recognizer = None

    def _get_user_inputs(self):
        """사용자 입력 받기"""
        self.api_key = st.text_input("OPENAI API KEY를 입력하세요.", type="password")
        self.file_image_plant = st.file_uploader("식물 사진만 업로드하세요!", type=['png', 'jpg', 'jpeg'])

    def _process_image(self):
        """식물 인식 실행 및 결과 표시"""
        if not (self.api_key and self.file_image_plant):
            return

        self.recognizer = PlantIdentifier(self.api_key)
        st.image(self.file_image_plant, width=350)

        with st.spinner("식물 확인중..."):
            try:
                result = self.recognizer.recognize(self.file_image_plant)
                st.markdown(result)
            except requests.exceptions.RequestException as e:
                st.error(f"API 요청 오류: {e}")

    def run(self):
        """앱 실행"""
        st.header("식물 키우기 도우미")
        self._get_user_inputs()
        self._process_image()


if __name__ == "__main__":
    app = PlantApp()
    app.run()