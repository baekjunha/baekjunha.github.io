# 백준하 기술 블로그와 포트폴리오

GitHub Pages로 운영하는 블로그와 포트폴리오입니다. 개발 학습 글은 Jekyll의 Chirpy 테마로 보여주고, 포트폴리오 페이지는 별도의 HTML로 관리합니다.

## 로컬에서 미리 보기

배포 워크플로와 같은 Ruby **3.3**, Bundler, Git LFS를 준비합니다. 저장소 폴더에서 다음 명령을 실행하세요.

~~~powershell
git lfs install
git lfs pull
bundle install
bundle exec jekyll serve
~~~

Jekyll이 터미널에 표시한 로컬 주소를 엽니다. 포트폴리오는 그 주소의 `/portfolio/`, 블로그는 `/blog/`에서 확인할 수 있습니다. 미리보기에서 이미지나 영상이 빠지면 Git LFS 파일이 물리적으로 내려왔는지 먼저 확인하세요.

## 편집할 위치

| 파일 | 역할 |
| --- | --- |
| [`_config.yml`](./_config.yml) | 블로그와 테마 설정 |
| [`blog/index.html`](./blog/index.html) | 블로그 입구 |
| [`portfolio/index.html`](./portfolio/index.html) | 포트폴리오 화면 |
| [`.github/workflows/pages-deploy.yml`](./.github/workflows/pages-deploy.yml) | GitHub Pages 빌드와 배포 |

새 글은 `_posts`에 날짜가 들어간 Markdown 파일로 추가하고, 발행 전 작업은 `_drafts`에서 관리합니다.

## 테마 원본 안내

# Chirpy Starter

[![Gem Version](https://img.shields.io/gem/v/jekyll-theme-chirpy)][gem]&nbsp;
[![GitHub license](https://img.shields.io/github/license/cotes2020/chirpy-starter.svg?color=blue)][mit]

When installing the [**Chirpy**][chirpy] theme through [RubyGems.org][gem], Jekyll can only read files in the folders
`_data`, `_layouts`, `_includes`, `_sass` and `assets`, as well as a small part of options of the `_config.yml` file
from the theme's gem. If you have ever installed this theme gem, you can use the command
`bundle info --path jekyll-theme-chirpy` to locate these files.

The Jekyll team claims that this is to leave the ball in the user’s court, but this also results in users not being
able to enjoy the out-of-the-box experience when using feature-rich themes.

To fully use all the features of **Chirpy**, you need to copy the other critical files from the theme's gem to your
Jekyll site. The following is a list of targets:

```shell
.
├── _config.yml
├── _plugins
├── _tabs
└── index.html
```

To save you time, and also in case you lose some files while copying, we extract those files/configurations of the
latest version of the **Chirpy** theme and the [CD][CD] workflow to here, so that you can start writing in minutes.

## Usage

Check out the [theme's docs](https://github.com/cotes2020/jekyll-theme-chirpy/wiki).

## Contributing

This repository is automatically updated with new releases from the theme repository. If you encounter any issues or want to contribute to its improvement, please visit the [theme repository][chirpy] to provide feedback.

## License

This work is published under [MIT][mit] License.

[gem]: https://rubygems.org/gems/jekyll-theme-chirpy
[chirpy]: https://github.com/cotes2020/jekyll-theme-chirpy/
[CD]: https://en.wikipedia.org/wiki/Continuous_deployment
[mit]: https://github.com/cotes2020/chirpy-starter/blob/master/LICENSE
