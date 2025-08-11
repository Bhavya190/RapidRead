import React, { useState, useEffect } from 'react';
import { Card, Badge, Button } from 'react-bootstrap';
import { useNavigate } from 'react-router-dom';

const NewsCard = ({ news, showFullContent = false }) => {
  const [isReading, setIsReading] = useState(false);
  const [imageError, setImageError] = useState(false);
  const navigate = useNavigate();

  const handleReadAloud = () => {
    try {
      if (isReading) {
        speechSynthesis.cancel();
        setIsReading(false);
        return;
      }

      // Get text to read
      let text = showFullContent ? news.full_news : news.summary_text;
      
      // Handle undefined/empty text
      if (!text || text.trim() === '' || text === 'undefined' || text === 'null') {
        text = news.title || 'No content available to read';
      }

      // Clean the text
      const cleanText = text
        .replace(/<[^>]*>/g, '')
        .replace(/undefined|null/gi, '')
        .replace(/\s+/g, ' ')
        .trim();
      
      if (!cleanText || cleanText.length < 5) {
        alert('No readable content available');
        return;
      }

      // Check browser support
      if (!('speechSynthesis' in window)) {
        alert('Text-to-speech not supported in your browser');
        return;
      }

      const utterance = new SpeechSynthesisUtterance(cleanText);
      
      utterance.rate = 0.9;
      utterance.pitch = 1;
      utterance.volume = 1;
      
      utterance.onstart = () => setIsReading(true);
      utterance.onend = () => setIsReading(false);
      utterance.onerror = (event) => {
        console.error('Speech error:', event.error);
        setIsReading(false);
        alert('Text-to-speech failed. Please try again.');
      };
      
      speechSynthesis.speak(utterance);
      
    } catch (error) {
      console.error('Text-to-speech error:', error);
      setIsReading(false);
      alert('Text-to-speech encountered an error');
    }
  };

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      if (isReading) {
        speechSynthesis.cancel();
      }
    };
  }, [isReading]);

  const handleCardClick = () => {
    if (!showFullContent) {
      navigate(`/news/${news.id}`);
    }
  };

  const formatDate = (dateString) => {
    try {
      return new Date(dateString).toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      });
    } catch (error) {
      return 'Date unavailable';
    }
  };

  return (
    <Card 
      className={`news-card mb-3 position-relative ${!showFullContent ? 'h-100' : ''} shadow-sm`}
      onClick={handleCardClick}
      style={{ cursor: !showFullContent ? 'pointer' : 'default' }}
    >
      <Button
        variant={isReading ? "danger" : "outline-primary"}
        size="sm"
        className="position-absolute top-0 end-0 m-2"
        style={{ zIndex: 10 }}
        onClick={(e) => {
          e.stopPropagation();
          handleReadAloud();
        }}
        title={isReading ? 'Stop reading' : 'Read aloud'}
      >
        {isReading ? '⏹️ Stop' : '🔊 Play'}
      </Button>

      {news.img && !imageError && (
        <Card.Img 
          variant="top" 
          src={news.img} 
          alt={news.img_description || news.title}
          style={{ height: '200px', objectFit: 'cover' }}
          onError={() => setImageError(true)}
          loading="lazy"
        />
      )}

      <Card.Body className="d-flex flex-column">
        <div className="d-flex justify-content-between align-items-start mb-2">
          <Badge bg="secondary" className="category-badge">
            {news.category}
          </Badge>
          <small className="text-muted">
            {formatDate(news.time_stamp)}
          </small>
        </div>

        <Card.Title className="h5">
          {news.title}
        </Card.Title>

        {news.under_title && (
          <Card.Subtitle className="mb-2 text-muted">
            {news.under_title}
          </Card.Subtitle>
        )}

        <Card.Text className="flex-grow-1">
          {showFullContent ? (
            <div>
              <h6>Summary:</h6>
              <p className="text-primary mb-3">
                {news.summary_text || 'No summary available'}
              </p>
              <h6>Full Article:</h6>
              <div 
                className="full-article-content"
                dangerouslySetInnerHTML={{ 
                  __html: news.full_news?.replace(/\n/g, '<br />') || 'Full content not available'
                }} 
              />
            </div>
          ) : (
            news.summary_text || 
            (news.full_news?.substring(0, 150) + '...') || 
            'No preview available'
          )}
        </Card.Text>

        {!showFullContent && (
          <div className="mt-auto pt-2">
            <Button 
              variant="primary" 
              size="sm"
              onClick={(e) => {
                e.stopPropagation();
                navigate(`/news/${news.id}`);
              }}
              className="w-100"
            >
              Read Full Article
            </Button>
          </div>
        )}
      </Card.Body>
    </Card>
  );
};

export default NewsCard;
