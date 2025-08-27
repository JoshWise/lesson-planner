# Bluehost Deployment Guide

## Prerequisites

1. **Bluehost Account**: Ensure you have a Bluehost hosting account with Python support enabled
2. **Domain**: Your domain should be properly configured
3. **Python Support**: Contact Bluehost support to enable Python on your hosting plan

## Deployment Steps

### Step 1: Prepare Your Files

Ensure you have all the following files in your project directory:

```
├── app.py                 # Main Flask application
├── passenger_wsgi.py      # Bluehost deployment file
├── requirements.txt       # Python dependencies
├── .htaccess             # Apache configuration
├── templates/
│   └── index.html        # Main HTML template
├── static/
│   ├── css/
│   │   └── style.css     # Application styles
│   └── js/
│       └── app.js        # Frontend JavaScript
└── README.md             # Documentation
```

### Step 2: Upload to Bluehost

1. **Access File Manager**: Log into your Bluehost control panel
2. **Navigate to public_html**: Go to your domain's public_html directory
3. **Upload Files**: Upload all project files to the public_html directory
4. **Set Permissions**: Ensure the following permissions:
   - Directories: 755
   - Files: 644
   - `passenger_wsgi.py`: 644

### Step 3: Install Python Dependencies

1. **Access SSH**: Use Bluehost's SSH access or terminal
2. **Navigate to Directory**: `cd public_html`
3. **Install Dependencies**: 
   ```bash
   pip install -r requirements.txt
   ```

### Step 4: Configure Python Version

1. **Create .python-version file** (if needed):
   ```bash
   echo "3.9" > .python-version
   ```

### Step 5: Test the Application

1. **Visit Your Domain**: Go to `https://yourdomain.com`
2. **Test Features**:
   - Try parsing the sample calendar URL
   - Upload the sample_lessons.txt file
   - Test lesson mapping functionality

## Troubleshooting

### Common Issues

1. **500 Internal Server Error**:
   - Check error logs in Bluehost control panel
   - Verify `passenger_wsgi.py` file exists and has correct permissions
   - Ensure all dependencies are installed

2. **Static Files Not Loading**:
   - Verify `.htaccess` file is uploaded
   - Check file permissions
   - Clear browser cache

3. **Python Not Working**:
   - Contact Bluehost support to enable Python
   - Verify Python version compatibility

4. **Import Errors**:
   - Check that all dependencies are installed
   - Verify `requirements.txt` is complete

### Error Logs

To view error logs:
1. Log into Bluehost control panel
2. Go to "Advanced" → "Error Logs"
3. Look for Python/Flask related errors

### File Permissions

If you encounter permission issues:
```bash
chmod 644 *.py
chmod 644 *.txt
chmod 644 .htaccess
chmod 755 templates/
chmod 755 static/
chmod 755 static/css/
chmod 755 static/js/
```

## Security Considerations

1. **Change Secret Key**: Update the secret key in `app.py`
2. **HTTPS**: Ensure your domain uses HTTPS
3. **File Uploads**: The application only accepts text files
4. **Input Validation**: All inputs are validated server-side

## Performance Optimization

1. **Enable Caching**: Static files are cached for 1 month
2. **Compression**: Enable gzip compression in Bluehost
3. **CDN**: Consider using a CDN for static assets

## Maintenance

1. **Regular Updates**: Keep dependencies updated
2. **Backup**: Regularly backup your application files
3. **Monitoring**: Monitor error logs for issues

## Support

If you encounter issues:
1. Check this troubleshooting guide
2. Review Bluehost's Python documentation
3. Contact Bluehost support for hosting-specific issues
4. Check the application logs for detailed error messages

## Local Development

For local development and testing:
```bash
# Install dependencies
pip install -r requirements.txt

# Run the application
python app.py

# Access at http://localhost:5001
```

## Testing

Use the provided test script:
```bash
python test_app.py
```

This will test the basic functionality of your application.
