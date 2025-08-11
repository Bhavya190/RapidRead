import React, { useState, useEffect } from 'react';
import { Container, Row, Col, Card, Form, Button, Alert } from 'react-bootstrap';
import { useAuth } from '../contexts/AuthContext';
import { useTheme } from '../contexts/ThemeContext';

const Profile = () => {
  const { user, updateUserProfile } = useAuth();
  const { theme } = useTheme();
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState('');
  const [error, setError] = useState('');
  const [themePreference, setThemePreference] = useState(theme);

  useEffect(() => {
    if (user?.profile?.theme_preference) {
      setThemePreference(user.profile.theme_preference);
    }
  }, [user]);

  const handleUpdateTheme = async (newTheme) => {
    try {
      setLoading(true);
      const result = await updateUserProfile({ theme_preference: newTheme });
      
      if (result.success) {
        setThemePreference(newTheme);
        setSuccess('Theme preference updated successfully!');
        setTimeout(() => setSuccess(''), 3000);
      } else {
        setError(result.error || 'Failed to update theme preference');
        setTimeout(() => setError(''), 3000);
      }
    } catch (error) {
      setError('Failed to update theme preference');
      setTimeout(() => setError(''), 3000);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Container>
      <Row className="justify-content-center">
        <Col md={8}>
          <h1 className="mb-4">Profile Settings</h1>

          {success && (
            <Alert variant="success" dismissible onClose={() => setSuccess('')}>
              {success}
            </Alert>
          )}

          {error && (
            <Alert variant="danger" dismissible onClose={() => setError('')}>
              {error}
            </Alert>
          )}

          {/* User Information */}
          <Card className="mb-4">
            <Card.Header>
              <h5>User Information</h5>
            </Card.Header>
            <Card.Body>
              <Row>
                <Col md={6}>
                  <Form.Group className="mb-3">
                    <Form.Label>Username</Form.Label>
                    <Form.Control
                      type="text"
                      value={user?.username || ''}
                      readOnly
                      className="bg-light"
                    />
                  </Form.Group>
                </Col>
                <Col md={6}>
                  <Form.Group className="mb-3">
                    <Form.Label>Email</Form.Label>
                    <Form.Control
                      type="email"
                      value={user?.email || ''}
                      readOnly
                      className="bg-light"
                    />
                  </Form.Group>
                </Col>
              </Row>
              <Row>
                <Col md={6}>
                  <Form.Group className="mb-3">
                    <Form.Label>First Name</Form.Label>
                    <Form.Control
                      type="text"
                      value={user?.first_name || ''}
                      readOnly
                      className="bg-light"
                    />
                  </Form.Group>
                </Col>
                <Col md={6}>
                  <Form.Group className="mb-3">
                    <Form.Label>Last Name</Form.Label>
                    <Form.Control
                      type="text"
                      value={user?.last_name || ''}
                      readOnly
                      className="bg-light"
                    />
                  </Form.Group>
                </Col>
              </Row>
            </Card.Body>
          </Card>

          {/* Theme Preferences */}
          <Card className="mb-4">
            <Card.Header>
              <h5>Theme Preferences</h5>
            </Card.Header>
            <Card.Body>
              <Form.Group className="mb-3">
                <Form.Label>Preferred Theme</Form.Label>
                <div>
                  <Form.Check
                    type="radio"
                    id="theme-light"
                    name="theme"
                    label="Light Theme"
                    checked={themePreference === 'light'}
                    onChange={() => handleUpdateTheme('light')}
                    disabled={loading}
                  />
                  <Form.Check
                    type="radio"
                    id="theme-dark"
                    name="theme"
                    label="Dark Theme"
                    checked={themePreference === 'dark'}
                    onChange={() => handleUpdateTheme('dark')}
                    disabled={loading}
                  />
                </div>
                <Form.Text className="text-muted">
                  Choose your preferred theme for the application.
                </Form.Text>
              </Form.Group>
            </Card.Body>
          </Card>

          {/* Account Statistics */}
          <Card>
            <Card.Header>
              <h5>Account Statistics</h5>
            </Card.Header>
            <Card.Body>
              <Row>
                <Col md={6}>
                  <div className="text-center">
                    <h4 className="text-primary">
                      {user?.favorite_categories?.length || 0}
                    </h4>
                    <p className="text-muted">Favorite Categories</p>
                  </div>
                </Col>
                <Col md={6}>
                  <div className="text-center">
                    <h4 className="text-success">
                      {user?.profile?.created_at 
                        ? new Date(user.profile.created_at).toLocaleDateString()
                        : 'N/A'
                      }
                    </h4>
                    <p className="text-muted">Member Since</p>
                  </div>
                </Col>
              </Row>
            </Card.Body>
          </Card>
        </Col>
      </Row>
    </Container>
  );
};

export default Profile;