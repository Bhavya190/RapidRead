import React, { useState, useEffect } from 'react';
import { Container, Row, Col, Card, Button, Form, Alert, Spinner, Badge } from 'react-bootstrap';
import NewsCard from '../components/NewsCard';
import { newsAPI } from '../services/api';
import { useAuth } from '../contexts/AuthContext';

const Dashboard = () => {
  const { user } = useAuth();
  const [newsList, setNewsList] = useState([]);
  const [categories, setCategories] = useState([]);
  const [favoriteCategories, setFavoriteCategories] = useState([]);
  const [selectedCategory, setSelectedCategory] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [scraping, setScraping] = useState(false);

  useEffect(() => {
    initializeDashboard();
  }, []);

  const initializeDashboard = async () => {
    try {
      setLoading(true);
      
      // Fetch all data in parallel
      await Promise.all([
        fetchAllCategories(),
        fetchFavoriteCategories(),
      ]);
      
    } catch (error) {
      setError('Failed to load dashboard data');
      console.error('Dashboard error:', error);
    } finally {
      setLoading(false);
    }
  };

  // ✅ FIX: Ensure we get ALL categories from backend
  const fetchAllCategories = async () => {
    try {
      const response = await newsAPI.getCategories();
      console.log('Fetched categories:', response.data); // Debug log
      
      // Handle different response formats
      let categoriesData = response.data;
      if (Array.isArray(categoriesData)) {
        setCategories(categoriesData);
      } else if (categoriesData.results) {
        setCategories(categoriesData.results);
      } else {
        console.error('Unexpected categories format:', categoriesData);
        setCategories([]);
      }
    } catch (error) {
      console.error('Error fetching categories:', error);
      // Fallback: Set default categories if API fails
      setCategories([
        { name: 'Politics', count: 0 },
        { name: 'Culture', count: 0 },
        { name: 'India', count: 0 },
        { name: 'World', count: 0 },
        { name: 'Film and TV', count: 0 },
        { name: 'Music', count: 0 },
        { name: 'Books and Ideas', count: 0 },
        { name: 'Business and Economy', count: 0 },
        { name: 'Science and Technology', count: 0 },
        { name: 'Latest', count: 0 },
        { name: 'Opinion', count: 0 }
      ]);
    }
  };

  const fetchFavoriteCategories = async () => {
    try {
      const response = await newsAPI.getFavoriteCategories();
      const favCategories = response.data || [];
      setFavoriteCategories(favCategories);
      
      // Auto-select first favorite and load its news
      if (favCategories.length > 0) {
        const firstFav = favCategories[0].category;
        setSelectedCategory(firstFav);
        await loadNewsForCategory(firstFav);
      }
    } catch (error) {
      console.error('Error fetching favorite categories:', error);
    }
  };

  const loadNewsForCategory = async (category) => {
    if (!category) return;
    
    try {
      const response = await newsAPI.getNews({ category });
      setNewsList(response.data.results || response.data || []);
    } catch (error) {
      console.error(`Error loading news for ${category}:`, error);
      setNewsList([]);
    }
  };

  const handleCategoryChange = async (e) => {
    const category = e.target.value;
    setSelectedCategory(category);
    
    if (category) {
      await loadNewsForCategory(category);
      setSuccess(`Switched to ${category} news`);
      setTimeout(() => setSuccess(''), 2000);
    } else {
      setNewsList([]);
    }
  };

  const addFavoriteCategory = async (category) => {
    try {
      await newsAPI.addFavoriteCategory(category);
      await fetchFavoriteCategories();
      setSuccess(`Added ${category} to favorites`);
      setTimeout(() => setSuccess(''), 3000);
    } catch (error) {
      setError('Failed to add favorite category');
      setTimeout(() => setError(''), 3000);
    }
  };

  const removeFavoriteCategory = async (category) => {
    try {
      await newsAPI.removeFavoriteCategory(category);
      await fetchFavoriteCategories();
      
      // If removed category was selected, clear selection
      if (selectedCategory === category) {
        setSelectedCategory('');
        setNewsList([]);
      }
      
      setSuccess(`Removed ${category} from favorites`);
      setTimeout(() => setSuccess(''), 3000);
    } catch (error) {
      setError('Failed to remove favorite category');
      setTimeout(() => setError(''), 3000);
    }
  };

  const handleScrapeNews = async () => {
    if (!selectedCategory) {
      setError('Please select a category first');
      setTimeout(() => setError(''), 3000);
      return;
    }

    try {
      setScraping(true);
      await newsAPI.scrapeNews(selectedCategory, 10);
      setSuccess(`Successfully scraped fresh news from ${selectedCategory}`);
      
      // Reload news for the current category
      await loadNewsForCategory(selectedCategory);
      
      setTimeout(() => setSuccess(''), 5000);
    } catch (error) {
      setError('Failed to scrape news. Please try again.');
      setTimeout(() => setError(''), 3000);
    } finally {
      setScraping(false);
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

  const favoriteCategNames = favoriteCategories.map(fc => fc.category);

  return (
    <Container>
      <Row className="mb-4">
        <Col>
          <h1>Welcome back, {user?.first_name || user?.username}!</h1>
          <p className="text-muted">
            {selectedCategory 
              ? `Showing ${selectedCategory} news` 
              : 'Select a category to view news'
            }
          </p>
        </Col>
      </Row>

      {error && (
        <Alert variant="danger" dismissible onClose={() => setError('')}>
          {error}
        </Alert>
      )}

      {success && (
        <Alert variant="success" dismissible onClose={() => setSuccess('')}>
          {success}
        </Alert>
      )}

      {/* ✅ DEBUG: Show categories count */}
      {categories.length === 0 && (
        <Alert variant="warning">
          No categories loaded. Check your backend API at /api/news/categories/
        </Alert>
      )}

      {/* Category Selection and Management */}
      <Row className="mb-4">
        <Col md={6}>
          <Card>
            <Card.Header>
              <h5>Select Category to View News</h5>
            </Card.Header>
            <Card.Body>
              {/* ✅ MAIN CATEGORY SELECTOR - Shows ALL categories */}
              <Form.Select 
                value={selectedCategory}
                onChange={handleCategoryChange}
                className="mb-3"
              >
                <option value="">Choose a news category...</option>
                {categories.map((cat, index) => (
                  <option key={cat.name || index} value={cat.name || cat}>
                    {cat.name || cat} {cat.count !== undefined ? `(${cat.count} articles)` : ''}
                  </option>
                ))}
              </Form.Select>

              {selectedCategory && (
                <Button
                  variant="success"
                  onClick={handleScrapeNews}
                  disabled={scraping}
                  className="w-100"
                >
                  {scraping ? 'Scraping...' : `Scrape Fresh ${selectedCategory} News`}
                </Button>
              )}
            </Card.Body>
          </Card>
        </Col>

        <Col md={6}>
          <Card>
            <Card.Header>
              <h5>Manage Favorite Categories</h5>
            </Card.Header>
            <Card.Body>
              {favoriteCategories.length > 0 ? (
                <div className="mb-3">
                  {favoriteCategories.map(fc => (
                    <Badge 
                      key={fc.id}
                      bg="primary" 
                      className="me-2 mb-2 p-2"
                      style={{ cursor: 'pointer' }}
                      onClick={() => removeFavoriteCategory(fc.category)}
                      title="Click to remove"
                    >
                      {fc.category} ✕
                    </Badge>
                  ))}
                </div>
              ) : (
                <p>No favorite categories yet. Add some below!</p>
              )}

              {/* ✅ ADD FAVORITE SELECTOR - Shows ALL available categories */}
              <Form.Select 
                value=""
                onChange={(e) => e.target.value && addFavoriteCategory(e.target.value)}
              >
                <option value="">Add a favorite category...</option>
                {categories
                  .filter(cat => {
                    const catName = cat.name || cat;
                    return !favoriteCategNames.includes(catName);
                  })
                  .map((cat, index) => (
                    <option key={cat.name || index} value={cat.name || cat}>
                      {cat.name || cat} {cat.count !== undefined ? `(${cat.count} articles)` : ''}
                    </option>
                  ))
                }
              </Form.Select>
            </Card.Body>
          </Card>
        </Col>
      </Row>

      {/* News Display */}
      <Row>
        <Col>
          <h3 className="mb-4">
            {selectedCategory 
              ? `${selectedCategory} News` 
              : 'Select a Category to View News'
            }
          </h3>
          
          {newsList.length > 0 ? (
            <Row>
              {newsList.map(article => (
                <Col key={article.id} md={6} lg={4} className="mb-4">
                  <NewsCard news={article} />
                </Col>
              ))}
            </Row>
          ) : (
            <Card className="text-center p-4">
              <Card.Body>
                <h5>
                  {selectedCategory 
                    ? `No news found for ${selectedCategory}` 
                    : 'No category selected'
                  }
                </h5>
                <p>
                  {selectedCategory 
                    ? `Try scraping fresh content for ${selectedCategory}.`
                    : "Select a favorite category above to view news."
                  }
                </p>
              </Card.Body>
            </Card>
          )}
        </Col>
      </Row>
    </Container>
  );
};

export default Dashboard;
