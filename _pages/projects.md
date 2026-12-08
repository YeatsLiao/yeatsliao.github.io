---
layout: default
permalink: /projects/
title: "项目"
author_profile: true
---

<style>
  .project-section-title {
    margin: 1.5em 0 0.8em;
    padding-left: 12px;
    border-left: 4px solid #007bff;
    font-size: 1.3em;
    font-weight: 600;
  }
  /* 精选项目：左图右文大卡 */
  .featured-card {
    display: flex;
    background: #fff;
    border: 1px solid #f1f3f5;
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 2px 8px rgba(0,0,0,0.02);
    transition: all 0.3s ease;
    margin-bottom: 20px;
  }
  .featured-card:hover {
    transform: translateY(-3px);
    box-shadow: 0 8px 16px rgba(0,0,0,0.06);
    border-color: #e2e8f0;
  }
  .featured-card .featured-cover {
    flex: 0 0 40%;
    display: block;
  }
  .featured-card .featured-cover img {
    width: 100%;
    height: 100%;
    object-fit: contain;
    background: #f8f9fa;
    aspect-ratio: 16 / 9;
  }
  .featured-card .featured-body {
    flex: 1;
    padding: 1.4em 1.6em;
    display: flex;
    flex-direction: column;
  }
  @media (max-width: 768px) {
    .featured-card { flex-direction: column; }
    .featured-card .featured-cover { flex: none; }
  }
  .featured-card h3 {
    margin: 0 0 0.5em 0;
    font-size: 1.2em;
  }
  .featured-card h3 a { color: #212529; text-decoration: none; }
  .featured-card h3 a:hover { color: #007bff; }
  /* 分类网格紧凑小卡（项目多也不乱） */
  .project-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(230px, 1fr));
    gap: 14px;
  }
  @media (max-width: 768px) {
    .project-grid { grid-template-columns: 1fr; }
  }
  .project-card {
    display: flex;
    flex-direction: column;
    background: #fff;
    border: 1px solid #e9ecef;
    border-radius: 8px;
    padding: 1em 1.1em;
    transition: border-color 0.2s ease;
  }
  .project-card:hover {
    border-color: #ced4da;
  }
  .project-card h3 {
    margin: 0 0 0.4em 0;
    font-size: 1em;
  }
  .project-card h3 a { color: #212529; text-decoration: none; }
  .project-card h3 a:hover { color: #007bff; }
  .project-card .project-desc {
    font-size: 0.85em;
    margin-bottom: 0.8em;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }
  .project-desc {
    flex: 1;
    font-size: 0.92em;
    color: #495057;
    line-height: 1.6;
    margin-bottom: 1em;
  }
  .project-tags {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }
  .project-tags span {
    font-size: 0.75em;
    padding: 2px 10px;
    border-radius: 20px;
    background: #f1f3f5;
    color: #495057;
  }
  .featured-body, .project-card { min-width: 0; }
  .featured-body .project-desc { flex: none; margin-bottom: 0.7em; }
  .project-meta {
    display: flex;
    flex-wrap: wrap;
    align-items: baseline;
    gap: 6px 14px;
    margin-bottom: 0.7em;
    font-size: 0.78em;
    color: #495057;
  }
  .project-stars strong { color: #212529; font-variant-numeric: tabular-nums; }
  .project-role { font-weight: 600; }
  .project-contribution {
    margin: 0 0 0.6em;
    font-size: 0.85em;
    line-height: 1.7;
    color: #343a40;
  }
  .project-evidence {
    display: flex;
    flex-wrap: wrap;
    gap: 0 16px;
    padding: 0;
    margin: 0 0 0.8em;
    list-style: none;
    font-size: 0.78em;
  }
  .project-evidence li { margin: 0; }
  .project-evidence a { display: inline-block; padding: 6px 0; text-underline-offset: 3px; }
  .project-card h3, .featured-body h3 { overflow-wrap: anywhere; }
  .project-data-note { font-size: 0.78em; color: #495057; line-height: 1.7; }
  .featured-body .project-tags { margin-top: auto; }
  .project-evidence a:focus-visible, .featured-card a:focus-visible, .project-card h3 a:focus-visible {
    outline: 2px solid #007bff;
    outline-offset: 3px;
  }
  @media (prefers-reduced-motion: reduce) {
    .featured-card { transition: none; }
    .featured-card:hover { transform: none; }
  }
</style>

<header>
  <h1 class="page__title">项目</h1>
</header>

<p>
  <span class="i18n-zh">我参与的开源项目与做出来的作品。更多仓库见 <a href="https://github.com/YeatsLiao?tab=repositories">GitHub</a> 和 <a href="https://atomgit.com/yeatsliao1">AtomGit</a>。</span>
  <span class="i18n-en">Open source contributions and projects I have built. More repositories on <a href="https://github.com/YeatsLiao?tab=repositories">GitHub</a> and <a href="https://atomgit.com/yeatsliao1">AtomGit</a>.</span>
</p>
<p class="project-data-note"><span class="i18n-zh">Star 为项目整体数据，更新于 {{ site.data.projects.verified_on }}；我的贡献见各项 PR、提交或 Issue 记录。</span><span class="i18n-en">Stars are project-wide counts, checked on {{ site.data.projects.verified_on }}. My contributions are linked as PRs, commits, or issues.</span></p>

{% comment %} 封面：优先 image 字段，其次 GitHub OpenGraph 自动生成图 {% endcomment %}

<h2 class="project-section-title"><span class="i18n-zh">精选项目</span><span class="i18n-en">Featured</span></h2>

{% for category in site.data.projects.categories %}
{% for project in category.items %}
{% if project.featured %}
<div class="featured-card">
  {% capture cover_url %}{% if project.image %}{{ project.image | relative_url }}{% elsif project.repo %}https://opengraph.githubassets.com/1/{{ project.repo }}{% endif %}{% endcapture %}
  {% if cover_url != "" %}
  <a class="featured-cover" href="{{ project.link }}">
    <img src="{{ cover_url }}" alt="{{ project.name }}" loading="lazy">
  </a>
  {% endif %}
  <div class="featured-body">
    <h3>{% if project.link %}<a href="{{ project.link }}">{{ project.name }}</a>{% else %}{{ project.name }}{% endif %}</h3>
    <div class="project-desc"><span class="i18n-zh">{{ project.desc.zh }}</span><span class="i18n-en">{{ project.desc.en }}</span></div>
    {% include project-contribution.html project=project %}
    <div class="project-tags">{% for tag in project.tags %}<span>{{ tag }}</span>{% endfor %}</div>
  </div>
</div>
{% endif %}
{% endfor %}
{% endfor %}

{% for category in site.data.projects.categories %}
{% assign category_items = category.items | where_exp: "item", "item.featured != true" %}
{% if category_items.size > 0 %}
<h2 class="project-section-title"><span class="i18n-zh">{{ category.name.zh }}</span><span class="i18n-en">{{ category.name.en }}</span></h2>

<div class="project-grid">
  {% for project in category.items %}
  {% unless project.featured %}
  <div class="project-card">
    <h3>{% if project.link %}<a href="{{ project.link }}">{{ project.name }}</a>{% else %}{{ project.name }}{% endif %}</h3>
    <div class="project-desc"><span class="i18n-zh">{{ project.desc.zh }}</span><span class="i18n-en">{{ project.desc.en }}</span></div>
    {% include project-contribution.html project=project %}
    <div class="project-tags" style="margin-top: auto;">{% for tag in project.tags %}<span>{{ tag }}</span>{% endfor %}</div>
  </div>
  {% endunless %}
  {% endfor %}
</div>
{% endif %}
{% endfor %}
