import React, { useState, useEffect } from 'react';
import { Container, Row, Col, Form, Button, Spinner, Alert } from 'react-bootstrap';
import NewsCard from '../components/NewsCard';
import { newsAPI } from '../services/api';

const Home = () => {
  const [news, setNews] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [filters, setFilters] = useState({
    category: '',
    search: '',
  });
  const [currentPage, setCurrentPage] = useState(1);
  const [hasMore, setHasMore] = useState(true);

  useEffect(() => {
    fetchCategories();
    fetchNews();
  }, []);

  useEffect(() => {
    setCurrentPage(1);
    fetchNews(true);
  }, [filters]);

  const fetchCategories = async () => {
    try {
      const response = await newsAPI.getCategories();
      setCategories(response.data);
    } catch (error) {
      console.error('Error fetching categories:', error);
    }
  };

  const fetchNews = async (reset = false) => {
    try {
      setLoading(true);
      const params = {
        ...filters,
        page: reset ? 1 : currentPage,
      };

      const response = await newsAPI.getNews(params);
      const newNews = response.data.results || [];

      if (reset) {
        setNews(newNews);
      } else {
        setNews(prev => [...prev, ...newNews]);
      }

      setHasMore(!!response.data.next);
      setError('');
    } catch (error) {
      setError('Failed to fetch news. Please try again.');
      console.error('Error fetching news:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleFilterChange = (field, value) => {
    setFilters(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const loadMore = () => {
    setCurrentPage(prev => prev + 1);
    fetchNews();
  };

  return (
    <Container>
      <Row className="mb-4">
        <Col>
          <h1 className="text-center mb-4">Latest News</h1>
          
          {/* Filters */}
          <Row className="mb-4">
            <Col md={6}>
              <Form.Group>
                <Form.Label>Category</Form.Label>
                <Form.Select
                  value={filters.category}
                  onChange={(e) => handleFilterChange('category', e.target.value)}
                >
                  <option value="">All Categories</option>
                  {categories.map(cat => (
                    <option key={cat.name} value={cat.name}>
                      {cat.name} ({cat.count})
                    </option>
                  ))}
                </Form.Select>
              </Form.Group>
            </Col>
            <Col md={6}>
              <Form.Group>
                <Form.Label>Search</Form.Label>
                <Form.Control
                  type="text"
                  placeholder="Search news..."
                  value={filters.search}
                  onChange={(e) => handleFilterChange('search', e.target.value)}
                />
              </Form.Group>
            </Col>
          </Row>
        </Col>
      </Row>

      {error && (
        <Alert variant="danger" dismissible onClose={() => setError('')}>
          {error}
        </Alert>
      )}

      {/* News Grid */}
      <Row>
        {news.map(article => (
          <Col key={article.id} md={6} lg={4} className="mb-4">
            <NewsCard news={article} />
          </Col>
        ))}
      </Row>

      {/* Loading and Load More */}
      {loading && news.length === 0 && (
        <div className="text-center">
          <Spinner animation="border" role="status">
            <span className="visually-hidden">Loading...</span>
          </Spinner>
        </div>
      )}

      {!loading && news.length === 0 && (
        <div className="text-center">
          <p>No news articles found.</p>
        </div>
      )}

      {hasMore && !loading && news.length > 0 && (
        <div className="text-center mb-4">
          <Button variant="outline-primary" onClick={loadMore}>
            Load More
          </Button>
        </div>
      )}
    </Container>
  );
};

export default Home;