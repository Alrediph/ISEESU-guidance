// Handle document downloads before Docsify's document-level link navigation.
document.addEventListener('click', async (event) => {
  const link = event.target.closest('.file-list a[download]');
  if (!link) return;

  event.preventDefault();
  event.stopImmediatePropagation();

  const url = new URL(link.getAttribute('href'), document.baseURI);
  link.setAttribute('aria-busy', 'true');
  try {
    const response = await fetch(url);
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const blobUrl = URL.createObjectURL(await response.blob());
    const temporaryLink = document.createElement('a');
    temporaryLink.href = blobUrl;
    temporaryLink.download = link.getAttribute('download') || decodeURIComponent(url.pathname.split('/').pop());
    document.body.appendChild(temporaryLink);
    temporaryLink.click();
    temporaryLink.remove();
    setTimeout(() => URL.revokeObjectURL(blobUrl), 60000);
  } catch (error) {
    console.error('文件下载失败', error);
    window.alert('文件下载失败，请稍后重试。');
  } finally {
    link.removeAttribute('aria-busy');
  }
}, true);
