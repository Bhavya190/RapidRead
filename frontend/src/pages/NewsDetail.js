import React, { useState, useEffect } from 'react';
import { Container, Row, Col, Spinner, Alert, Button } from 'react-bootstrap';
import { useParams, useNavigate } from 'react-router-dom';
import NewsCard from '../components/NewsCard';
import { newsAPI } from '../services/api';

const NewsDetail = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [news, setNews] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchNewsDetail();
  }, [id]);

  const fetchNewsDetail = async () => {
    try {
      setLoading(true);
      const response = await newsAPI.getNewsById(id);
      setNews(response.data);
      setError('');
    } catch (error) {
      setError('Failed to fetch news details. Please try again.');
      console.error('Error fetching news detail:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <Container className="text-center mt-5">
        <Spinner animation="border" role="status">
          <span className="visually-hidden">Loading...</span>
        </Spinner>
      </Container>
    );
  }

  if (error) {
    return (
      <Container>
        <Row className="justify-content-center">
          <Col md={8}>
            <Alert variant="danger">
              {error}
            </Alert>
            <div className="text-center">
              <Button variant="primary" onClick={() => navigate(-1)}>
                Go Back
              </Button>
            </div>
          </Col>
        </Row>
      </Container>
    );
  }

  if (!news) {
    return (
      <Container>
        <Row className="justify-content-center">
          <Col md={8}>
            <Alert variant="warning">
              News article not found.
            </Alert>
            <div className="text-center">
              <Button variant="primary" onClick={() => navigate('/')}>
                Back to Home
              </Button>
            </div>
          </Col>
        </Row>
      </Container>
    );
  }

  return (
    <Container>
      <Row className="mb-3">
        <Col>
          <Button 
            variant="outline-secondary" 
            onClick={() => navigate(-1)}
            className="mb-3"
          >
            ← Back
          </Button>
        </Col>
      </Row>

      <Row className="justify-content-center">
        <Col lg={10}>
          <NewsCard news={news} showFullContent={true} />
        </Col>
      </Row>
    </Container>
  );
};

export default NewsDetail;