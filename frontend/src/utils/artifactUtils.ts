import type { ArtifactType } from '@/store/useChatStore';

export interface ExtractedArtifact {
  hasArtifact: boolean;
  artifact: {
    type: ArtifactType;
    content: string;
    title: string;
  } | null;
  textContent: string;
}

export function extractArtifact(messageContent: string): ExtractedArtifact {
  if (!messageContent) {
    return { hasArtifact: false, artifact: null, textContent: '' };
  }

  // Common titles to extract if possible
  const getTitle = (type: ArtifactType) => {
    switch (type) {
      case 'html': return 'Web Page Preview';
      case 'css': return 'Stylesheet';
      case 'markdown': return 'Markdown Document';
      case 'code': return 'Code Snippet';
    }
  };

  // 1. Look for HTML block
  const htmlMatch = messageContent.match(/```html\n([\s\S]*?)```/);
  if (htmlMatch) {
    const content = htmlMatch[1].trim();
    const textContent = messageContent.replace(htmlMatch[0], '').trim();
    return {
      hasArtifact: true,
      artifact: { type: 'html', content, title: getTitle('html') },
      textContent
    };
  }

  // 2. Look for CSS block
  const cssMatch = messageContent.match(/```css\n([\s\S]*?)```/);
  if (cssMatch) {
    const content = cssMatch[1].trim();
    const textContent = messageContent.replace(cssMatch[0], '').trim();
    return {
      hasArtifact: true,
      artifact: { type: 'css', content, title: getTitle('css') },
      textContent
    };
  }

  // 3. Look for Markdown block
  const mdMatch = messageContent.match(/```markdown\n([\s\S]*?)```/);
  if (mdMatch) {
    const content = mdMatch[1].trim();
    const textContent = messageContent.replace(mdMatch[0], '').trim();
    return {
      hasArtifact: true,
      artifact: { type: 'markdown', content, title: getTitle('markdown') },
      textContent
    };
  }

  // 4. Look for raw HTML string starting with <!DOCTYPE html> or <html
  const rawHtmlMatch = messageContent.match(/(<!DOCTYPE html>|<html[\s\S]*?>)[\s\S]*<\/html>/i);
  if (rawHtmlMatch) {
    const content = rawHtmlMatch[0].trim();
    const textContent = messageContent.replace(rawHtmlMatch[0], '').trim();
    return {
      hasArtifact: true,
      artifact: { type: 'html', content, title: getTitle('html') },
      textContent
    };
  }
  
  // 5. Look for Javascript/Typescript or other large blocks if needed
  const codeMatch = messageContent.match(/```(javascript|typescript|js|ts|python|py)\n([\s\S]*?)```/);
  if (codeMatch && codeMatch[2].split('\n').length > 10) {
    // Only extract large code blocks as artifacts
    const content = codeMatch[0].trim(); // keep the backticks for rendering
    const textContent = messageContent.replace(codeMatch[0], '').trim();
    return {
      hasArtifact: true,
      artifact: { type: 'code', content, title: getTitle('code') },
      textContent
    };
  }

  return { hasArtifact: false, artifact: null, textContent: messageContent };
}
