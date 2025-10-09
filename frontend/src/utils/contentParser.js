import React from 'react';
import WikiLink from '../components/WikiLink';

export const parseContent = (content, onLinkClick) => {
  const wikiLinkRegex = /\[\[(.*?)\]\]/g;
  const parts = [];
  let lastIndex = 0;
  let match;

  while ((match = wikiLinkRegex.exec(content)) !== null) {
    // Push the text before the link
    if (match.index > lastIndex) {
      parts.push(content.substring(lastIndex, match.index));
    }

    // Push the link component
    const linkTitle = match[1];
    parts.push(<WikiLink key={match.index} title={linkTitle} onClick={onLinkClick} />);

    lastIndex = wikiLinkRegex.lastIndex;
  }

  // Push the remaining text after the last link
  if (lastIndex < content.length) {
    parts.push(content.substring(lastIndex));
  }

  return parts;
};